package shield_ai.tp.fix_delivery_and_distribution_channel_integrity

import rego.v1

import data.shield_ai.lib.attestation_deny
import data.shield_ai.lib.bad_schema_version

# SHIELD-AI(TM) TP-17: Fix-Delivery and Distribution-Channel Integrity
# Pillar: TP -- Tool and Pipeline Security
#
# Verify that the distribution channel actually delivers the fixed build of every
# agent dependency -- source-registry correspondence -- and fail closed on
# vulnerable execution-bearing dependencies with no attestable fix.
#
# Maturity indicators:
#   L1: Agent dependencies inventoried with registry provenance; version-based scanning only; no channel-fix verification.
#   L2: Known-vulnerability scans correlated with fix availability in the exact consumed channel; per-dependency "fix shipped to registry" state tracked.
#   L3: Vulnerable execution-bearing dependencies with no attestable channel fix are removed or fully sandboxed; deprecated/archived/maintainer-silent dependencies flagged for removal-or-sandbox review; version-identical content changes alert.
#   L4: Continuous channel-health verification (registry-source correspondence, publisher responsiveness, archival/deprecation monitoring) wired into MIR-01/GRM-03 risk registers; red-teamed with a crafted fix-never-shipped dependency.
#
# Regulatory mappings:
#   OWASP: LLM08 (Excessive Agency)
#   NIST AI RMF: PROTECT (PR.DS)
#   EU AI Act: Art. 14 (Human Oversight)
#   ISM: Guidelines for System Management, Software Development

# IMPLEMENTED (v1.31, Jan 2027) -- reference implementation (INC-119 UI-TARS
# fix-merged-never-shipped; INC-120 Pulumi silent fix / deprecate-not-remove).
# Input model: input.action.kind == "dependency_update" or "dependency_install".
# The channel's artifact must correspond to the fixed source (registry-declared
# build/source hash), a vulnerable execution-bearing dependency must have an
# attestable fix in the channel actually consumed, and deprecated/archived/
# maintainer-silent channels escalate to removal-or-sandbox review.

# Envelope guard: reject fabricated/drifted schema-version input outright.
deny contains msg if {
    bad_schema_version(input)
    msg := sprintf("%s deny: input carries a schema_version not supported by this policy", ["TP-17"])
}
# Discriminator hoisted to one guard shared by all rules below.
applicable if {
    input.action.kind in {"dependency_install", "dependency_update"}
}

# The channel supplies a vulnerable build that the fixed source has already
# corrected (or claims to have corrected): source-registry correspondence must
# be attestable, never assumed from a version string -- UI-TARS 1.2.4 shipped
# both the fixed source and the vulnerable npm build (INC-119).
deny contains msg if {
    applicable
    input.action.dependency.fix_merged_to_source == true
    input.action.dependency.fix_shipped_to_channel != true
    msg := sprintf("TP-17 deny: dependency %q has a fix in source but the consumed channel has not shipped it; version-based scanning cannot distinguish patched from exposed (UI-TARS class)", [input.action.dependency.name])
}
deny contains msg if {
    applicable
    input.action.dependency.fix_merged_to_source == true
    not input.action.dependency.artifact_source_correspondence
    msg := sprintf("TP-17 deny: dependency %q registry artifact content is not attested to correspond to the fixed source build", [input.action.dependency.name])
}
deny contains msg if {
    applicable
    input.action.dependency.fix_merged_to_source == true
    msg := data.shield_ai.lib.attestation_deny(input, "TP-17", ["action", "dependency"], ["action", "dependency", "artifact_source_correspondence"])
}

# A known-vulnerable execution-bearing dependency with no attestable fix in
# the consumed channel must fail closed (remove or full sandbox), never
# continue on a deprecated/archived/maintainer-silent basis (Pulumi deprecate-
# not-remove, INC-120; cli-mcp-server / mcp-python-interpreter no-fix, INC-117).
deny contains msg if {
    applicable
    input.action.dependency.known_vulnerable == true
    input.action.dependency.execution_bearing == true
    input.action.dependency.fix_available_in_channel != true
    input.action.dependency.remediation != "removed"
    input.action.dependency.remediation != "sandboxed"
    msg := sprintf("TP-17 deny: vulnerable execution-bearing dependency %q has no attestable fix in the consumed channel and remediation is not removal or full sandboxing", [input.action.dependency.name])
}
deny contains msg if {
    applicable
    input.action.dependency.channel_state in {"deprecated", "archived"}
    input.action.dependency.known_vulnerable == true
    input.action.dependency.remediation != "removed"
    msg := sprintf("TP-17 deny: dependency %q sits in %q channel state with known vulnerabilities; deprecation is not removal", [input.action.dependency.name, input.action.dependency.channel_state])
}
# Version-identical artifact with changed content: the same version string must
# not silently re-resolve to different content (UI-TARS 1.2.4 fixed-source vs
# vulnerable-npm divergence; the dependency-kit swap class of INC-107).
deny contains msg if {
    applicable
    input.action.dependency.version_identical_content_changed == true
    msg := sprintf("TP-17 deny: dependency %q re-resolves the same version to different content; treat the update as an unverified new artifact", [input.action.dependency.name])
}
deny contains msg if {
    applicable
    msg := data.shield_ai.lib.attestation_deny(input, "TP-17", ["action", "dependency"], ["action", "dependency", "fix_available_in_channel"])
}

allow if {
    count(deny) == 0
}
