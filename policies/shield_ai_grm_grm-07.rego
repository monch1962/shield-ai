package shield_ai.grm.oversight_and_authorization_delegation_boundary

import rego.v1

import data.shield_ai.lib.bad_schema_version

# SHIELD-AI(TM) GRM-07: Oversight and Authorization Delegation Boundary
# Pillar: GRM -- Governance and Risk Management
#
# Bound the delegation of review and decision-making to agents; keep non-delegable decision classes human-signed and independently verify AI-filtered review.
#
# IMPLEMENTED (v1.26, Dec 2026) -- reference implementation (INC-106 Apollo
# Research Handoff, November 23, 2026). Input model:
#   input.oversight = {
#     "non_delegable_register": bool,        # board-visible register of non-delegable decision classes exists
#     "human_signoff_logged": bool,          # each non-delegable decision logged with human sign-off
#     "override_path_audited": bool,         # audited override path exists
#     "ai_filtered_review_verified": bool,   # AI-filtered review slice independently sampled/verified by humans
#     "detection_efficacy_measured": bool,   # end-to-end detection efficacy measured against seeded flaws
#     "time_to_review_patch_measured": bool, # time-to-review-and-patch measured
#     "depth_of_oversight_reported": bool    # depth-of-oversight-delegation tracked and reported
#   }

# Envelope guard: reject fabricated/drifted schema-version input outright.
deny contains msg if {
    bad_schema_version(input)
    msg := sprintf("%s deny: input carries a schema_version not supported by this policy", ["GRM-07"])
}

deny contains msg if {
    not input.oversight.non_delegable_register
    msg := "GRM-07 deny: no board-visible register of non-delegable decision classes (safety gates, release sign-off, financial approvals, evaluation-chain integrity)"
}
deny contains msg if {
    not input.oversight.human_signoff_logged
    msg := "GRM-07 deny: non-delegable decisions are not logged with human sign-off (oversight delegation must be a governed decision, not silent drift)"
}
deny contains msg if {
    input.oversight.human_signoff_logged
    not input.oversight.override_path_audited
    msg := "GRM-07 deny: override of a non-delegable decision exists without an audited override path"
}
deny contains msg if {
    not input.oversight.ai_filtered_review_verified
    msg := "GRM-07 deny: AI-filtered review slice is not independently sampled and verified by humans (agent-review-of-agent-output without independent verification)"
}
deny contains msg if {
    not input.oversight.detection_efficacy_measured
    msg := "GRM-07 deny: end-to-end detection efficacy of the review loop is not measured against deliberately seeded flaws"
}
deny contains msg if {
    not input.oversight.time_to_review_patch_measured
    msg := "GRM-07 deny: time-to-review-and-patch is not measured for the review loop"
}
deny contains msg if {
    not input.oversight.depth_of_oversight_reported
    msg := "GRM-07 deny: depth-of-oversight-delegation is not tracked and reported (removal of human oversight must be visible)"
}

allow if {
    count(deny) == 0
}
