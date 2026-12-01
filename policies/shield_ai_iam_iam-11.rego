package shield_ai.iam.inter_agent_delegation_graph_trust_and_provenance

import rego.v1

import data.shield_ai.lib.bad_schema_version

# SHIELD-AI(TM) IAM-11: Inter-Agent Delegation Graph Trust and Provenance
# Pillar: IAM -- Identity and Access
#
# Require signed chain-of-custody across agent-to-agent delegation hops, ownership-bound context, verified capability claims, and a trust floor on delegation targets.
#
# IMPLEMENTED (v1.26, Dec 2026) -- reference implementation (INC-104 weakest-agent
# degradation arXiv 2611.17520; INC-105 A2ABreak arXiv 2609.10871). Input model:
#   input.delegation = {
#     "chain_id": string,
#     "hop_count": number,
#     "chain_custody_verified": bool,     # signed chain-of-custody token verified at every hop
#     "principal_propagated": bool,        # originating principal propagates across hops (never hop-local-only for multi-hop chains)
#     "context_ownership_bound": bool,     # cross-client context identifiers ownership-bound and verified
#     "capability_claims_verified": bool,  # peer capability/skill claims verified, not self-asserted
#     "task_class": "safety_critical" | "high_consequence" | "routine",
#     "trust_floor_met": bool,             # delegation target meets the task class's trust floor
#     "opaque_scope_bounded": bool,        # unattested opaque scope bounded
#     "results_verified_out_of_band": bool # consequential results verified out-of-band
#   }

# Envelope guard: reject fabricated/drifted schema-version input outright.
deny contains msg if {
    bad_schema_version(input)
    msg := sprintf("%s deny: input carries a schema_version not supported by this policy", ["IAM-11"])
}
# Discriminator hoisted to one guard shared by all rules below.
applicable if {
    input.delegation.hop_count > 0
}

deny contains msg if {
    applicable
    input.delegation.hop_count > 1
    not input.delegation.chain_custody_verified
    msg := sprintf("IAM-11 deny: multi-hop delegation chain %q lacks a verified chain-of-custody token at every hop", [input.delegation.chain_id])
}
deny contains msg if {
    applicable
    input.delegation.hop_count > 1
    not input.delegation.principal_propagated
    msg := sprintf("IAM-11 deny: multi-hop delegation chain %q does not propagate the originating principal across hops (identity must not be hop-local-only)", [input.delegation.chain_id])
}
deny contains msg if {
    applicable
    input.delegation.task_class == "safety_critical"
    not input.delegation.trust_floor_met
    msg := sprintf("IAM-11 deny: safety-critical task delegated below the trust floor of the task class (weakest-agent degradation: total-system safety lands at the weakest reader)", [input.delegation.chain_id])
}
deny contains msg if {
    applicable
    input.delegation.task_class == "high_consequence"
    not input.delegation.trust_floor_met
    msg := sprintf("IAM-11 deny: high-consequence task delegated below the trust floor of the task class", [input.delegation.chain_id])
}
deny contains msg if {
    applicable
    not input.delegation.context_ownership_bound
    msg := sprintf("IAM-11 deny: delegation chain %q operates with context identifiers that are not ownership-bound (cross-client context injection risk)", [input.delegation.chain_id])
}
deny contains msg if {
    applicable
    not input.delegation.capability_claims_verified
    msg := sprintf("IAM-11 deny: delegation chain %q accepted peer capability claims without verification (unattested skill claims)", [input.delegation.chain_id])
}
deny contains msg if {
    applicable
    input.delegation.task_class == "safety_critical"
    not input.delegation.opaque_scope_bounded
    msg := sprintf("IAM-11 deny: safety-critical delegation chain %q leaves unattested opaque scope unbounded", [input.delegation.chain_id])
}
deny contains msg if {
    applicable
    input.delegation.task_class == "safety_critical"
    not input.delegation.results_verified_out_of_band
    msg := sprintf("IAM-11 deny: safety-critical delegation chain %q results not verified out-of-band (opaque execution is untrusted)", [input.delegation.chain_id])
}

allow if {
    count(deny) == 0
}
