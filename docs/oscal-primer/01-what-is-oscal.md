# 01 · What is OSCAL?

**OSCAL** (pronounced "oss-cal") is the **Open Security Controls Assessment
Language**. It is a set of NIST standards that describe security controls in a
machine-readable way.

Here is the one-sentence version, and it is the one to keep in your head:

> OSCAL is a **standard format** for writing down security control
> information so computers can read it, compare it, and use it without a human
> retyping anything.

## The shipping container analogy

Think of OSCAL the way a modern port treats the shipping container.

Before containers, every ship, dock, and crane had to handle cargo in its own
way. Moving freight meant re-labelling, re-weighing, and re-settling at every
step. Containers made the load uniform, so any port could accept it and any
crane could move it.

Security control information used to be like loose cargo. A regulator
publishes controls as a PDF. An internal team retypes them into a spreadsheet.
A GRC tool imports the spreadsheet. An auditor compares the output by hand.
Every move risks drift and error.

OSCAL is the container. It gives the security world one uniform way to
represent the same material, so the regulator's published controls, your
system's response to them, and your auditor's findings can all be exchanged
machine-to-machine. The work of *comparing* controls no longer requires a
human at every step.

## What OSCAL represents

OSCAL standardises four or five related things, and they build on each other:

| OSCAL model | Plain English | What it is for |
|---|---|---|
| **Catalog** | The big list of controls | The regulator's full set, e.g. the Australian ISM |
| **Profile** | A chosen subset | A baseline, e.g. "all controls for PROTECTED data", or the Essential Eight |
| **System Security Plan (SSP)** | Your system's answer | How this specific system implements the controls it is in scope for |
| **Component definition** | A reusable building block | "This product, when configured this way, satisfies this control" |
| **Assessment results** | The audit findings | What was tested, what passed, what failed |

The central idea is the shared spine: everyone refers to the **same control
IDs** from the **same catalog**, so a control has one identity everywhere.

## What OSCAL is *not*

This matters as much as what it is, because the boundary is where people get
confused.

- **A scanner? No.** OSCAL does not look at your systems and tell you
  whether a control is met. It is the *format* the findings travel in.
- **A GRC platform? No.** It does not track incidents, assign owners,
  or run your compliance program. A GRC tool can read and write OSCAL, but
  OSCAL itself is the envelope, not the office.
- **A certifier? No.** Putting something in OSCAL does not make it
  compliant. It makes it *comparable*. The judgement about whether a control
  is satisfied stays a human and regulatory decision.
- **Just for government? No.** NIST wrote it for the US Federal
  market, but it is a data format. Australia's ASD publishes the ISM in OSCAL,
  and any organisation can use it.

## The one thing to remember

OSCAL turns the mess of proprietary, human-retyped security control data into
one standard, machine-readable format. That is its whole job. Everything else
in this primer follows from it.