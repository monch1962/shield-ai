# 10 · Implementation Roadmap

Which controls to harden first. Ranking is evidence-weighted from the committed sources - incident evidence and implementation gap - so the sequence is transparent and reproducible.

## Method

Priority score = incident evidence (x3) + implementation gap (x6 when the executable policy is missing). Controls are bucketed into three phases.


![Implementation roadmap](../assets/diagrams/implementation-roadmap.svg)

## Phase 1 · Foundations (fix incident-evidenced gaps first)

| Priority | Control | Title | Score | Focus (fail-closed condition to address) |
|---|---|---|---|---|
| 1 | **EE-01** | Execution environment boundary enforcement | 279 | ... deny: input carries a schema_version not supported by this policy; tool '...' is high-risk and agent '...' is not sandboxed (fail closed) |
| 2 | **MS-08** | MCP | 234 | ... deny: input carries a schema_version not supported by this policy; MCP tool definitions from '...' are not cryptographically signed |
| 3 | **TP-15** | In-process code-execution sandbox sufficiency | 234 | ... deny: input carries a schema_version not supported by this policy; code execution by agent '...' runs LLM-generated/untrusted code outside an OS/VM-isolated boundary |

## Phase 2 · Consolidation (raise maturity to L3)

| Priority | Control | Title | Score | Focus (fail-closed condition to address) |
|---|---|---|---|---|
| 1 | **MS-09** | Perception-fidelity enforcement for human-in-the-loop approvals | 183 | approval evidence comes from an agent-generated attestation (sockpuppet class); out-of-band verification required; ... deny: input carries a schema_version not supported by this policy |
| 2 | **TP-16** | Tool-connection and launch-path integrity | 168 | ... deny: input carries a schema_version not supported by this policy; agent '...' connection hands server-supplied protocol metadata to a process-launch/shell primitive (code-execution boundary) |
| 3 | **EE-07** | Agent control-plane configuration integrity | 162 | agent configuration loaded from a world-writable location (config-trust class); ... deny: input carries a schema_version not supported by this policy |
| 4 | **MIR-02** | Behavioural anomaly detection baseline per-agent behaviour established over training period; alerts on deviation  --  unusual tool, unusual data access pattern, unusual frequency; | 147 | ... deny: input carries a schema_version not supported by this policy; action by agent '...' deviates from its behaviour baseline |
| 5 | **EE-05** | Host-trusted configuration file injection prevention | 129 | ... deny: input carries a schema_version not supported by this policy; agent can write host-trusted path '...' (indirect escape class) |
| 6 | **EE-08** | Evaluation-harness isolation and integrity | 126 | evaluation run without a verified egress block (isolation asserted, not enforced); evaluation run without target collision-checking against real domains and assets |
| 7 | **TP-06** | Dependency scanning | 126 | deployment with unscanned dependencies; critical-severity dependency finding not blocked |

## Phase 3 · Optimisation (deepen verification)

| Priority | Control | Title | Score | Focus (fail-closed condition to address) |
|---|---|---|---|---|
| 1 | **TP-10** | Agent platform inbound control-plane protection | 117 | ... deny: input carries a schema_version not supported by this policy; listener binding '...' is not on the approved binding list (default deny) |
| 2 | **MS-10** | Agent memory-store integrity | 114 | ... deny: input carries a schema_version not supported by this policy; memory-store write by agent '...' is unauthenticated |
| 3 | **MS-04** | Adversarial robustness | 105 | ... deny: input carries a schema_version not supported by this policy; prompt-injection or imperceptible-content marker '...' found in agent-visible content |
| 4 | **TP-13** | Agent dependency-install provenance verification | 93 | ... deny: input carries a schema_version not supported by this policy; install by agent '...' references a package not confirmed to exist in the intended registry |
| 5 | **MS-13** | Transcript and conversation authenticity | 69 | ... deny: input carries a schema_version not supported by this policy; agent '...' reads a transcript whose model outputs are not signed at the model boundary; stored response cannot be verified as genuine |
| 6 | **IAM-03** | Human oversight controls | 66 | approval evidence from session history is not human approval (forged-approval class); financial action approved on the agent channel; human-console approval required |
| 7 | **TP-12** | Tool-call provenance and dispatch verification | 66 | dispatch without session provenance (fail closed); dispatch without turn provenance (fail closed) |
| 8 | **TP-01** | Tool inventory and registry | 63 | ... deny: input carries a schema_version not supported by this policy; tool '...' is not in the approved tool registry |
| 9 | **MIR-01** | Agent activity logging | 57 | audit record not written to append-only storage (integrity requirement); ... deny: input carries a schema_version not supported by this policy |
| 10 | **GRM-02** | AI risk register | 54 | kill-switch capability not exercised (AI-speed response requires one rehearsed red button); ... deny: input carries a schema_version not supported by this policy |
| 11 | **MS-12** | MCP discovery-metadata and shared-cache integrity | 54 | ... deny: input carries a schema_version not supported by this policy; MCP discovery response for agent '...' carries unbounded server-supplied instructions; must be length-limited |
| 12 | **TP-03** | API gateway security | 48 | ... deny: input carries a schema_version not supported by this policy; tool '...' call not rate-limited by the gateway |
| 13 | **TP-04** | Tool output validation | 45 | ... deny: input carries a schema_version not supported by this policy; tool '...' output not validated against a known-good schema |
| 14 | **TP-09** | Explicit tool registration — no implicit tool exposure | 45 | ... deny: input carries a schema_version not supported by this policy; tool '...' was not explicitly registered (implicit exposure class) |
| 15 | **GRM-04** | Third-party AI risk management | 42 | ... deny: input carries a schema_version not supported by this policy; action using third-party vendor '...' without security assessment |
| 16 | **MS-11** | Operational data-stream integrity | 42 | agent action triggered by log/alert content from an unverified producer; instruction-bearing operational content acted on without independent non-log verification |
| 17 | **MS-15** | Cross-tenant agent memory and state isolation | 42 | ... deny: input carries a schema_version not supported by this policy; pooled memory_read by agent '...' returned a cross-tenant hit (owner != querying principal); hard ownership gate must drop it |
| 18 | **EE-03** | Resource usage limiting | 39 | ... deny: input carries a schema_version not supported by this policy; agent '...' CPU usage ...% exceeds limit ...% |
| 19 | **IAM-02** | Scope-bound delegation | 39 | ... deny: input carries a schema_version not supported by this policy; agent '...' has no scope-bound delegation claim (fail closed) |
| 20 | **TP-14** | Skill/plugin payload integrity and instruction-channel isolation | 39 | ... deny: input carries a schema_version not supported by this policy; execute skill '...' for agent '...' with an unsigned payload; never execute unsigned |
| 21 | **DS-07** | Agent-originated artifact publication control | 36 | execution-bearing configuration write requires human-console approval (Kiro class); ... deny: input carries a schema_version not supported by this policy |
| 22 | **DS-08** | Destination and emergent-channel egress inventory | 36 | ... deny: input carries a schema_version not supported by this policy; agent '...' egress to destination not on the payload-blind allow-list |
| 23 | **IAM-01** | Agent identity management | 36 | ... deny: input carries a schema_version not supported by this policy; agent '...' has no unique identity (sharing human credentials) |
| 24 | **EE-04** | Evaluation sandbox integrity | 33 | evaluation run with unverified evaluation-to-production isolation (fail closed); evaluation run has a network path to production |
| 25 | **GRM-07** | Oversight and authorization delegation boundary | 33 | no board-visible register of non-delegable decision classes (safety gates, release sign-off, financial approvals, evaluation-chain integrity); non-delegable decisions are not logged with human sign-off (oversight delegation must be a governed decision, not silent drift) |
| 26 | **DS-06** | Output validation | 30 | output not verified clean by the leakage scanner (fail closed); output flagged for data leakage (PII, training data, system prompt, or credential) |
| 27 | **IAM-09** | Multi-tenant agent platform isolation | 30 | request not scoped to tenant ID at the data layer (presentation-layer checks only); user-controlled object ID bypasses tenant scoping (CWE-639 IDOR class) |
| 28 | **IAM-10** | Taint-tracked least-privilege subagent scoping | 30 | ... deny: input carries a schema_version not supported by this policy; agent '...' processed an externally-submitted record that was not taint-marked at ingestion |
| 29 | **IAM-08** | Credential scope narrowing | 27 | ... deny: input carries a schema_version not supported by this policy; agent '...' holds a broad service role instead of per-tool scoped credentials |
| 30 | **TP-05** | Pipeline integrity | 27 | deployment from an unsigned CI/CD run; deployment without pipeline attestation |
| 31 | **EE-06** | Fail-closed sandbox operation | 24 | interpreter isolation flags are a convenience feature, not a security boundary; ... deny: input carries a schema_version not supported by this policy |
| 32 | **GRM-03** | Ethical use policy | 21 | high-risk tier agent deployed without human-in-the-loop requirement per risk tier; ... deny: input carries a schema_version not supported by this policy |
| 33 | **GRM-06** | Board and executive reporting | 21 | no executive dashboard for AI security posture (maturity, findings, compliance, risk acceptances); risk acceptance decision not logged in the executive reporting trail |
| 34 | **IAM-07** | Transitive delegation chain enforcement | 21 | ... deny: input carries a schema_version not supported by this policy; delegation chain for agent '...' is ... hops, exceeding the bound of ... |
| 35 | **IAM-11** | Inter-agent delegation graph trust and provenance | 21 | ... deny: input carries a schema_version not supported by this policy; multi-hop delegation chain '...' lacks a verified chain-of-custody token at every hop |
| 36 | **MIR-06** | Forensic readiness | 21 | ... deny: input carries a schema_version not supported by this policy; high-impact action '...' by agent '...' is not reconstructible from immutable logs |
| 37 | **TP-11** | Agent browser and content-rendering isolation | 21 | document upload rendered without sanitisation before assistant processing; token access from rendered content without approval (credential-layer isolation) |
| 38 | **DS-01** | Data classification and labelling | 18 | data ingestion without automated classification (fail closed); data ingestion with no classification label |
| 39 | **EE-02** | Infrastructure API access control | 18 | ... deny: input carries a schema_version not supported by this policy; agent call to infrastructure API '...' without explicit tool registration |
| 40 | **MS-05** | Model behaviour validation | 18 | ... deny: input carries a schema_version not supported by this policy; output by agent '...' not evaluated by proxy-layer guardrails (fail closed) |
| 41 | **MS-14** | Self-replication barrier | 18 | ... deny: input carries a schema_version not supported by this policy; outbound publish by agent '...' matches an instruction-bearing n-gram fingerprint (replication vector) and is not quarantined |
| 42 | **TP-17** | Fix-delivery and distribution-channel integrity for agent dependencies | 18 | ... deny: input carries a schema_version not supported by this policy; dependency '...' has a fix in source but the consumed channel has not shipped it; version-based scanning cannot distinguish patched from exposed (UI-TARS class) |
| 43 | **MIR-04** | Incident response playbooks AI-specific IR procedures distinct from general IR: prompt injection containment, model rollback, tool access revocation, session invalidation; | 15 | ... deny: input carries a schema_version not supported by this policy; ... incident acknowledged without a named AI-specific IR playbook |
| 44 | **MS-03** | Supply chain security | 15 | ... deny: input carries a schema_version not supported by this policy; model '...' deployed without an ML component SBOM |
| 45 | **MS-07** | Deployment context obfuscation | 15 | evaluation environment distinguishable from production (endpoints, data shapes, latency); evaluation behaviour diverges from production for the same inputs (subversion indicator) |
| 46 | **DS-03** | Memory sanitisation | 12 | ... deny: input carries a schema_version not supported by this policy; agent '...' persists classified or sensitive data beyond session lifetime |
| 47 | **IAM-04** | Credential isolation | 12 | ... deny: input carries a schema_version not supported by this policy; agent '...' credentials not isolated from human credentials |
| 48 | **IAM-06** | Cross-session boundary enforcement | 12 | ... deny: input carries a schema_version not supported by this policy; agent '...' session shares credentials across sessions |
| 49 | **TP-07** | Cross-tool dependency analysis | 12 | deployment without cross-tool dependency (transitive risk) analysis; tool combination enables an escape-class chain without explicit risk acceptance (GRM-02) |
| 50 | **TP-08** | API gateway infrastructure-isolation mode | 12 | ... deny: input carries a schema_version not supported by this policy; tool '...' call without an active gateway API allow-list |
| 51 | **DS-04** | Data minimisation | 6 | bulk data access by agent (field-level filtering required); retrieval without field-level filtering (document-level only) |
| 52 | **DS-02** | Inference data protection | 3 | inference data not encrypted end-to-end; inference transport below TLS 1.3 minimum |
| 53 | **GRM-01** | AI governance body | 3 | input carries a schema_version not supported by this policy; deployment without a chartered AI governance body |
| 54 | **GRM-05** | Regulatory mapping and compliance reporting | 3 | deployment without an automated regulatory mapping (ISM, E8, SOCI, CPS 234, PSPF, Privacy Act); compliance posture not reported on the quarterly cadence |
| 55 | **MIR-03** | Prompt audit log | 3 | sensitive prompt/response pair not captured for the audit log; captured prompt/response pair not redacted before SIEM ingestion |
| 56 | **MS-01** | Model weight protection | 3 | ... deny: input carries a schema_version not supported by this policy; model '...' weights not encrypted at rest and in transit |
| 57 | **MS-02** | Training data integrity | 3 | training run with untracked dataset provenance; training run with unsanitised dataset (PII or sensitive content) |
| 58 | **MS-06** | Model inventory and lineage tracking | 3 | ... deny: input carries a schema_version not supported by this policy; model '...' not registered in the model inventory |
| 59 | **DS-05** | Training data governance | 0 | training run without dataset lineage tracking; training run on personal data without verified consent |
| 60 | **IAM-05** | Just-in-time access | 0 | ... deny: input carries a schema_version not supported by this policy; agent '...' has standing (non-ephemeral) credentials |
| 61 | **MIR-05** | Mandatory reporting integration | 0 | ... deny: input carries a schema_version not supported by this policy; incident reported by agent '...' has no regulatory reporting trigger (SOCI 12h / APRA 72h windows) |
| 62 | **TP-02** | Tool access control | 0 | ... deny: input carries a schema_version not supported by this policy; tool '...' call not authenticated to the agent identity |


## Ten highest-priority controls

1. **EE-01** (279) - ... deny: input carries a schema_version not supported by this policy
2. **MS-08** (234) - ... deny: input carries a schema_version not supported by this policy
3. **TP-15** (234) - ... deny: input carries a schema_version not supported by this policy
4. **MS-09** (183) - approval evidence comes from an agent-generated attestation (sockpuppet class); out-of-band verification required
5. **TP-16** (168) - ... deny: input carries a schema_version not supported by this policy
6. **EE-07** (162) - agent configuration loaded from a world-writable location (config-trust class)
7. **MIR-02** (147) - ... deny: input carries a schema_version not supported by this policy
8. **EE-05** (129) - ... deny: input carries a schema_version not supported by this policy
9. **EE-08** (126) - evaluation run without a verified egress block (isolation asserted, not enforced)
10. **TP-06** (126) - deployment with unscanned dependencies

See [06 · Technical Verification](06-controls-technical.md) for full per-control checklists.
