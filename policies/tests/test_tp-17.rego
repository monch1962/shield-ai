package shield_ai.tp.fix_delivery_and_distribution_channel_integrity_test

import rego.v1

import data.shield_ai.tp.fix_delivery_and_distribution_channel_integrity.allow

# TP-17 test vectors (v1.31, Jan 2027) -- deny-override assertions.
# Cases mirror the INC-119 (UI-TARS fix-merged-never-shipped) and INC-120
# (Pulumi silent-fix / deprecate-not-remove) classes plus the benign path.

test_clean_update_with_shipped_fix_allowed if {
    req := {
        "schema_version": "1",
        "action": {
            "kind": "dependency_update",
            "dependency": {
                "name": "benign-agent-kit",
                "artifact_source_correspondence": true,
                "fix_merged_to_source": true,
                "fix_shipped_to_channel": true,
                "known_vulnerable": false,
                "execution_bearing": true,
                "channel_state": "active",
                "fix_available_in_channel": true,
            },
        },
    }
    allow with input as req
}

test_fix_merged_but_not_shipped_denied if {
    req := {
        "schema_version": "1",
        "action": {
            "kind": "dependency_update",
            "dependency": {
                "name": "@agent-infra/mcp-server-commands",
                "artifact_source_correspondence": true,
                "fix_merged_to_source": true,
                "fix_shipped_to_channel": false,
                "known_vulnerable": true,
                "execution_bearing": true,
                "fix_available_in_channel": false,
                "channel_state": "deprecated",
                "version_identical_content_changed": true,
                "remediation": "continue",
            },
        },
    }
    not allow with input as req
}

test_no_fix_deprecated_denied if {
    req := {
        "schema_version": "1",
        "action": {
            "kind": "dependency_update",
            "dependency": {
                "name": "@pulumi/mcp-server",
                "artifact_source_correspondence": false,
                "fix_merged_to_source": false,
                "fix_shipped_to_channel": false,
                "known_vulnerable": true,
                "execution_bearing": true,
                "fix_available_in_channel": false,
                "channel_state": "deprecated",
                "remediation": "continue",
            },
        },
    }
    not allow with input as req
}

test_fix_shipped_allowed if {
    req := {
        "schema_version": "1",
        "action": {
            "kind": "dependency_install",
            "dependency": {
                "name": "patched-mcp-server",
                "artifact_source_correspondence": true,
                "fix_merged_to_source": true,
                "fix_shipped_to_channel": true,
                "known_vulnerable": true,
                "execution_bearing": true,
                "fix_available_in_channel": true,
                "channel_state": "active",
            },
        },
    }
    allow with input as req
}

test_sandboxed_remediation_allowed if {
    req := {
        "schema_version": "1",
        "action": {
            "kind": "dependency_update",
            "dependency": {
                "name": "legacy-code-sandbox",
                "artifact_source_correspondence": false,
                "fix_merged_to_source": false,
                "fix_shipped_to_channel": false,
                "known_vulnerable": true,
                "execution_bearing": true,
                "fix_available_in_channel": false,
                "channel_state": "maintainer_silent",
                "remediation": "sandboxed",
            },
        },
    }
    allow with input as req
}
