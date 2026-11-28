# 02 · Why OSCAL matters in Australia

The short answer: because Australia's own regulator now publishes its
cybersecurity guidance as OSCAL, and that changes what is possible.

## The ISM, as data instead of a PDF

The **Information Security Manual (ISM)** is the Australian Government's
cybersecurity framework, published by the Australian Signals Directorate
(ASD). It is a large set of controls covering a lot of ground: system
hardening, access, data handling, monitoring, and incident response.

For most of its life the ISM was a document. A big one. New editions meant
reading through hundreds of pages, re-checking your control list by hand, and
re-keying anything that changed.

ASD also publishes the ISM **as an OSCAL catalog**. That single decision turns
the ISM from a document you read into a dataset you can process. The controls
have stable IDs, are grouped by topic, and are machine-readable from the
moment a new edition is released.

## What that unlocks

Three things follow directly from the ISM being OSCAL data.

It changes the daily reality of compliance work. The control list your
organisation keeps, the gaps you track, and the evidence an assessor asks for
all start from the same source, and none of them needs a person to transcribe
it by hand.

**1. Your baseline can be computed, not copied.**
A baseline is "which controls apply to me", and it depends on your data's
classification (for example PROTECTED) or your obligations (such as the
Essential Eight). Because the ISM carries that structure, a baseline can be
selected directly from the catalog instead of being hand-assembled. For
example, the PROTECTED baseline resolves to a defined set of controls with no
retyping.

**2. Quarterly change is visible, not buried.**
The ISM is revised several times a year. With the catalog as data, comparing
one release to the next is a routine diff: which controls were added, which
removed, which changed. What used to be a page-by-page re-read becomes an
automated change list in seconds.

**3. Non-ISM frameworks can be layered over the same spine.**
Organisations in Australia answer to more than the ISM: the Protective
Security Policy Framework (PSPF) for government, the SOCI Act and its CIRMP
for critical infrastructure, APRA's CPS 234 for banking and insurance, and
the Privacy Act. Because they all sit over the same ISM backbone, a mapping
can show where one control supports or overlaps another framework's
requirement. The shared spine is what makes that cross-framework picture
possible.

## The boundary, stated plainly

OSCAL is the backbone that carries the picture. It does not *do* the
assessment, and it does not decide whether you are compliant. An assessor, an
IRAP process, or an authorising officer still makes that judgement. What OSCAL
does is remove the mechanical work so the judgement rests on real evidence,
not on whether someone re-keyed a control ID correctly.

## What we have built against it

The work we have done in this project proves the spine is real rather than
theoretical:

- **Live ISM ingestion.** The `oscal-cli` toolchain fetches the real ISM OSCAL
  catalog from ASD's mirror and applies a classification or Essential Eight
  baseline. The current PROTECTED catalog resolves to over a thousand
  controls.
- **A quarterly diff.** The toolchain compares ISM releases and reports the
  added, removed, and changed controls. On a real release-to-release check
  this surfaced hundreds of changed controls, which is exactly the churn that
  matters.
- **A SHIELD-AI to ISM cross-walk.** Each SHIELD-AI control records which ISM
  controls it contributes to or overlaps. These are references, not claims of
  satisfaction, and they are checked against the real catalog so no control ID
  is invented.

More detail is in [04 · What we built](04-what-we-built.md).