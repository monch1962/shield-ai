# 14 · Controls → ISM OSCAL Reference Map

Per-control mapping of SHIELD-AI to the Australian Signals Directorate Information Security
Manual (ISM) OSCAL controls. Every row is a **reference**: the ISM control(s) the SHIELD-AI
control **contributes to / overlaps**. It is **not** a satisfaction or equivalence claim — an
ISM control covers far more than agentic AI. The overlay is maintained by hand in
`data/ism_crosswalk.json` and regenerated into this view at each cycle.

- Controls mapped: **69** of 69
- Controls with at least one ISM reference: **67**
- Controls with no single direct ISM anchor: **2** (they are agentic-AI-specific)
- Distinct ISM controls cited: **101**

> This map is human-reviewed at the quarterly ISM release cadence and must be read as
> non-certifying in any client or assessment artifact.

### EE — Execution Environment

| Control | SHIELD-AI control | ISM controls (reference) |
| --- | --- | --- |
| **EE-01** | Execution environment boundary enforcement | `ism-0843`, `ism-1490`, `ism-1656` |
| **EE-02** | Infrastructure API access control | `ism-1774`, `ism-1863`, `ism-2160` |
| **EE-03** | Resource usage limiting | `ism-2021`, `ism-2091` |
| **EE-04** | Evaluation sandbox integrity | `ism-1460`, `ism-1607` |
| **EE-05** | Host-trusted configuration file injection prevention | `ism-1491`, `ism-1584` |
| **EE-06** | Fail-closed sandbox operation | `ism-2057`, `ism-principle-det-03` |
| **EE-07** | Agent control-plane configuration integrity | `ism-2161`, `ism-principle-pro-17` |
| **EE-08** | Evaluation-harness isolation and integrity | `ism-0400`, `ism-1419`, `ism-1607` |

### MS — Model Security

| Control | SHIELD-AI control | ISM controls (reference) |
| --- | --- | --- |
| **MS-01** | Model weight protection | `ism-1059`, `ism-principle-pro-08` |
| **MS-02** | Training data integrity | `ism-0072`, `ism-2087`, `ism-2088` |
| **MS-03** | Supply chain security | `ism-1452`, `ism-1567`, `ism-1568`, `ism-principle-pro-16` |
| **MS-04** | Adversarial robustness | `ism-1924`, `ism-2114`, `ism-principle-det-02` |
| **MS-05** | Model behaviour validation | `ism-2114`, `ism-2134`, `ism-principle-det-03` |
| **MS-06** | Model inventory and lineage tracking | `ism-1737`, `ism-2134`, `ism-2135` |
| **MS-07** | Deployment context obfuscation | *no single direct ISM control* |
| **MS-08** | MCP | `ism-1235`, `ism-2115` |
| **MS-09** | Perception-fidelity enforcement for human-in-the-loop approvals | `ism-2113`, `ism-principle-gov-08` |
| **MS-10** | Agent memory-store integrity | `ism-1607`, `ism-2088` |
| **MS-11** | Operational data-stream integrity | `ism-1607`, `ism-2072` |
| **MS-12** | MCP discovery-metadata and shared-cache integrity | `ism-1235`, `ism-2115` |
| **MS-13** | Transcript and conversation authenticity | `ism-0138`, `ism-2123` |
| **MS-14** | Self-replication barrier | *no single direct ISM control* |
| **MS-15** | Cross-tenant agent memory and state isolation | `ism-2092`, `ism-2093`, `ism-principle-pro-19` |

### IAM — Identity & Access

| Control | SHIELD-AI control | ISM controls (reference) |
| --- | --- | --- |
| **IAM-01** | Agent identity management | `ism-2133`, `ism-2134`, `ism-principle-pro-13` |
| **IAM-02** | Scope-bound delegation | `ism-2092`, `ism-principle-det-04` |
| **IAM-03** | Human oversight controls | `ism-2113`, `ism-principle-det-04`, `ism-principle-gov-08` |
| **IAM-04** | Credential isolation | `ism-principle-det-04`, `ism-principle-pro-13` |
| **IAM-05** | Just-in-time access | `ism-1507`, `ism-1508`, `ism-1649` |
| **IAM-06** | Cross-session boundary enforcement | `ism-1566`, `ism-principle-det-04` |
| **IAM-07** | Transitive delegation chain enforcement | `ism-1835`, `ism-1843`, `ism-1935` |
| **IAM-08** | Credential scope narrowing | `ism-1507`, `ism-1508`, `ism-1565` |
| **IAM-09** | Multi-tenant agent platform isolation | `ism-1182`, `ism-principle-pro-19`, `ism-principle-pro-20` |
| **IAM-10** | Taint-tracked least-privilege subagent scoping | `ism-1508`, `ism-2092`, `ism-principle-det-04` |

### DS — Data Security

| Control | SHIELD-AI control | ISM controls (reference) |
| --- | --- | --- |
| **DS-01** | Data classification and labelling | `ism-0009`, `ism-1636` |
| **DS-02** | Inference data protection | `ism-1984`, `ism-principle-pro-08` |
| **DS-03** | Memory sanitisation | `ism-0313`, `ism-1600`, `ism-1642` |
| **DS-04** | Data minimisation | `ism-2021`, `ism-2123` |
| **DS-05** | Training data governance | `ism-2087`, `ism-2088`, `ism-2114` |
| **DS-06** | Output validation | `ism-1924`, `ism-2057`, `ism-2118` |
| **DS-07** | Agent-originated artifact publication control | `ism-0661`, `ism-2112`, `ism-2158` |
| **DS-08** | Destination and emergent-channel egress inventory | `ism-2112`, `ism-2157`, `ism-2158` |

### TP — Tool & Pipeline Security

| Control | SHIELD-AI control | ISM controls (reference) |
| --- | --- | --- |
| **TP-01** | Tool inventory and registry | `ism-1643`, `ism-1730`, `ism-2054` |
| **TP-02** | Tool access control | `ism-2092`, `ism-2093`, `ism-2157` |
| **TP-03** | API gateway security | `ism-0546`, `ism-1774`, `ism-2160` |
| **TP-04** | Tool output validation | `ism-1924`, `ism-2057`, `ism-2118` |
| **TP-05** | Pipeline integrity | `ism-0912`, `ism-2033`, `ism-2120` |
| **TP-06** | Dependency scanning | `ism-1452`, `ism-1730`, `ism-2054` |
| **TP-07** | Cross-tool dependency analysis | `ism-1452`, `ism-2054`, `ism-2055` |
| **TP-08** | API gateway infrastructure-isolation mode | `ism-1460`, `ism-1604`, `ism-principle-pro-19` |
| **TP-09** | Explicit tool registration — no implicit tool exposure | `ism-1235`, `ism-1490`, `ism-1584` |
| **TP-10** | Agent platform inbound control-plane protection | `ism-1774`, `ism-2160`, `ism-principle-pro-17` |
| **TP-11** | Agent browser and content-rendering isolation | `ism-1412`, `ism-1486`, `ism-2158` |
| **TP-12** | Tool-call provenance and dispatch verification | `ism-0138`, `ism-2157`, `ism-principle-det-04` |
| **TP-13** | Agent dependency-install provenance verification | `ism-2027`, `ism-2055`, `ism-2056` |
| **TP-14** | Skill/plugin payload integrity and instruction-channel isolation | `ism-1235`, `ism-2027`, `ism-2115` |
| **TP-15** | In-process code-execution sandbox sufficiency | `ism-1235`, `ism-1607`, `ism-2115` |
| **TP-16** | Tool-connection and launch-path integrity | `ism-0138`, `ism-2027`, `ism-2157` |

### MIR — Monitoring, Logging & IR

| Control | SHIELD-AI control | ISM controls (reference) |
| --- | --- | --- |
| **MIR-01** | Agent activity logging | `ism-1405`, `ism-1983`, `ism-principle-det-01` |
| **MIR-02** | Behavioural anomaly detection baseline per-agent behaviour established over training period; alerts on deviation  --  unusual tool, unusual data access pattern, unusual frequency; | `ism-2114`, `ism-principle-det-02`, `ism-principle-det-04` |
| **MIR-03** | Prompt audit log | `ism-1405`, `ism-1989`, `ism-2123` |
| **MIR-04** | Incident response playbooks AI-specific IR procedures distinct from general IR: prompt injection containment, model rollback, tool access revocation, session invalidation; | `ism-0043`, `ism-0576`, `ism-principle-res-01` |
| **MIR-05** | Mandatory reporting integration | `ism-0123`, `ism-principle-res-02`, `ism-principle-res-05` |
| **MIR-06** | Forensic readiness | `ism-0138`, `ism-1790` |

### GRM — Governance & Risk

| Control | SHIELD-AI control | ISM controls (reference) |
| --- | --- | --- |
| **GRM-01** | AI governance body | `ism-principle-gov-01`, `ism-principle-gov-08` |
| **GRM-02** | AI risk register | `ism-0726`, `ism-2074`, `ism-principle-gov-09` |
| **GRM-03** | Ethical use policy | `ism-2074`, `ism-principle-gov-05` |
| **GRM-04** | Third-party AI risk management | `ism-1452`, `ism-1567`, `ism-1568`, `ism-principle-pro-16` |
| **GRM-05** | Regulatory mapping and compliance reporting | `ism-0027`, `ism-1634`, `ism-2074` |
| **GRM-06** | Board and executive reporting | `ism-0718`, `ism-2000`, `ism-principle-gov-07` |

## Notes

- Cross-references are **contributes-to / overlaps**; they never imply a SHIELD-AI control
  satisfies an ISM control.
- Two controls (MS-07 deployment-context obfuscation, MS-14 self-replication barrier) have no
  single direct ISM anchor; they are marked `no_direct_ism_anchor` rather than forced onto a
  misleading link.
- Source of truth: `data/ism_crosswalk.json`. Edit that file, then regenerate this view.
