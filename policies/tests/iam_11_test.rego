package shield_ai.iam.inter_agent_delegation_graph_trust_and_provenance_test

import rego.v1

import data.shield_ai.iam.inter_agent_delegation_graph_trust_and_provenance.allow

req_delegation(d) := {
    "delegation": object.union({
        "chain_id": "chain-1",
        "hop_count": 2,
        "chain_custody_verified": true,
        "principal_propagated": true,
        "context_ownership_bound": true,
        "capability_claims_verified": true,
        "task_class": "routine",
        "trust_floor_met": true,
        "opaque_scope_bounded": true,
        "results_verified_out_of_band": true,
    }, d),
}

test_clean_multi_hop_allowed if {
    allow with input as req_delegation({})
}

test_single_hop_routine_allowed if {
    allow with input as req_delegation({"hop_count": 1, "principal_propagated": false, "chain_custody_verified": false, "task_class": "routine", "context_ownership_bound": true})
}

test_no_chain_custody_denied if {
    not allow with input as req_delegation({"chain_custody_verified": false})
}

test_no_principal_propagation_denied if {
    not allow with input as req_delegation({"principal_propagated": false})
}

test_safety_critical_below_trust_floor_denied if {
    not allow with input as req_delegation({"task_class": "safety_critical", "trust_floor_met": false})
}

test_high_consequence_below_trust_floor_denied if {
    not allow with input as req_delegation({"task_class": "high_consequence", "trust_floor_met": false})
}

test_context_not_ownership_bound_denied if {
    not allow with input as req_delegation({"context_ownership_bound": false})
}

test_capability_claims_unverified_denied if {
    not allow with input as req_delegation({"capability_claims_verified": false})
}

test_safety_critical_opaque_unbounded_denied if {
    not allow with input as req_delegation({"task_class": "safety_critical", "opaque_scope_bounded": false})
}

test_safety_critical_results_unverified_denied if {
    not allow with input as req_delegation({"task_class": "safety_critical", "results_verified_out_of_band": false})
}
