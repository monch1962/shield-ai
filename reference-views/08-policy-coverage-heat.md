# 08 · Policy Coverage Heatmap

How deep is each control's executable verification? A glanceable grid of implementation status, deny-rule depth, and incident evidence per control, derived from the committed policies and incident catalogue so it stays current with the sources.

![Policy coverage heatmap](../assets/diagrams/policy-coverage-heat.svg)

## Verification depth by pillar

| Pillar | Controls | Implemented | Deny rules | Incident refs |
|---|---|---|---|---|
| **EE** | 8 | 8 | 26 | 270 |
| **MS** | 15 | 15 | 77 | 306 |
| **IAM** | 11 | 11 | 46 | 98 |
| **DS** | 8 | 8 | 37 | 47 |
| **TP** | 17 | 17 | 96 | 378 |
| **MIR** | 6 | 6 | 16 | 81 |
| **GRM** | 7 | 7 | 29 | 59 |

## Reading the heat

- **Implementation status** - `IMPL` is an executable policy; `stub` is declared but not yet enforced.
- **Deny rules** - how many fail-closed conditions the policy enforces.
- **Incidents** - how many catalogue events evidence the control class; intensity shades cool (low) to hot (high).
