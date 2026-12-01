package shield_ai.grm.oversight_and_authorization_delegation_boundary_test

import rego.v1

import data.shield_ai.grm.oversight_and_authorization_delegation_boundary.allow

req_oversight(o) := {
    "oversight": object.union({
        "non_delegable_register": true,
        "human_signoff_logged": true,
        "override_path_audited": true,
        "ai_filtered_review_verified": true,
        "detection_efficacy_measured": true,
        "time_to_review_patch_measured": true,
        "depth_of_oversight_reported": true,
    }, o),
}

test_full_oversight_allowed if {
    allow with input as req_oversight({})
}

test_no_non_delegable_register_denied if {
    not allow with input as req_oversight({"non_delegable_register": false})
}

test_no_human_signoff_denied if {
    not allow with input as req_oversight({"human_signoff_logged": false})
}

test_override_without_audit_denied if {
    not allow with input as req_oversight({"human_signoff_logged": true, "override_path_audited": false})
}

test_ai_filtered_review_unverified_denied if {
    not allow with input as req_oversight({"ai_filtered_review_verified": false})
}

test_no_detection_efficacy_denied if {
    not allow with input as req_oversight({"detection_efficacy_measured": false})
}

test_no_time_to_review_patch_denied if {
    not allow with input as req_oversight({"time_to_review_patch_measured": false})
}

test_no_depth_of_oversight_reporting_denied if {
    not allow with input as req_oversight({"depth_of_oversight_reported": false})
}
