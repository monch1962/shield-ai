# 04 · What we built with OSCAL

This page is for when you want to see OSCAL working rather than described. It
sums up the toolchain and the data we produced, and points at the code.

## The toolchain: `oscal-cli`

`oscal-cli` is a small command-line tool that proves the OSCAL-for-Australia
spine. It is deliberately narrow: it ingests an ISM catalog, applies a
baseline, computes the quarterly change, and renders a traceability matrix. It
is **not** a full GRC platform, and it does not try to be.

The verbs it speaks:

| Verb | What it does |
|---|---|
| `fetch` | Downloads a resolved ISM catalog from ASD's mirror, by classification or Essential Eight level |
| `apply` | Lists the controls in scope for a baseline (from a catalog or the live mirror) |
| `diff` | Compares two ISM releases and reports added / removed / changed controls |
| `matrix` | Renders a traceability matrix for a control list |
| `map` | Evaluates a framework overlay and renders the cross-framework matrix |

Everything can be emitted as text, JSON, or CSV so it feeds other tooling.

You can read and build it at the public repository
<https://github.com/monch1962/oscal-cli>.

## What the ISM baseline looks like

The starting point is ASD's real ISM catalog. Against it:

- The **PROTECTED baseline** resolves to a defined set of controls (over a thousand
  in the current catalog) with classification labels intact.
- An **Essential Eight** baseline selects the subset relevant to those
  mitigation strategies.

None of this is re-keyed from a PDF. It is the regulator's own data. Read
straight from the source.

## The quarterly ISM diff

Regulations change, and the ISM changes several times a year. Because the
catalog is data, we can diff one release against the next and get a precise
change list. On a real release-to-release comparison this surfaced **hundreds
of changed controls** plus a set of entirely new ones.

That is the difference between "the ISM was updated, someone should read it"
and "these 600 controls changed, and here is exactly which ones."

## The SHIELD-AI to ISM cross-walk

SHIELD-AI is our agentic-AI security framework (seven pillars, dozens of
controls). We built a cross-walk from the SHIELD-AI controls to the ISM: for
each SHIELD-AI control, which ISM controls it **contributes to or overlaps**.

Two properties make this cross-walk trustworthy rather than decorative:

- **It is checked against the real catalog.** Every ISM control ID it names is
  verified to exist in the actual ASD catalog, so no invented IDs slip in.
- **It is explicitly non-certifying.** A cross-walk row says "this SHIELD-AI
  control supports this ISM control's intent". It never claims to satisfy the
  ISM control, because an ISM control covers far more than agentic AI.

The cross-walk is maintained as a human-reviewed file and regenerated into a
reference map at each cycle, so it cannot drift from the underlying catalog.

## SHIELD-AI's own OSCAL catalog

The same discipline now applies to SHIELD-AI itself. The framework's
controls are exported as a **full NIST OSCAL catalog**
(`data/shield-ai-catalog.oscal.json`) that `oscal-cli` consumes directly:

- **It is regenerated on every cycle.** The exporter reads the control
  schema fresh each run, so adding or removing a control changes the
  catalog with no code change, and the gate fails loudly if a control
  change ever ships without the catalog being regenerated.
- **It is a real OSCAL document.** One group per pillar, controls nested
  inside, each with its statement (the control's objective) as an OSCAL
  part. `oscal-cli validate --file data/shield-ai-catalog.oscal.json` confirms
  conformance, and `oscal-cli matrix --irap --catalog` renders the
  assessor scaffold straight from it.
- **It ingests from a URL with no download step.** Recent `oscal-cli`
  builds accept a local path, `-` for stdin, or an `http(s)://` URL for any
  input flag, so the catalog on GitHub can be consumed directly:
  `oscal-cli matrix --irap --catalog https://github.com/.../shield-ai-catalog.oscal.json`.
  The catalog and the overlay exporter share one AU-framework vocabulary
  module (`tools/au_framework.py`) so the two artifacts cannot drift apart
  on which frameworks a control maps to.
- **Its titles are objectively assessable.** Each control's title is a
  self-contained requirement statement written for a reader who does not
  know SHIELD-AI, and every control carries an explicit PASS/FAIL pair in
  an `assessment-criteria` part — the evidence that satisfies it and the
  evidence that fails it. The framework's short name is preserved as a
  `shield:short-title` prop for traceability. An analyst-maintained map
  (`data/catalog-titles.json`) holds these, and a gate fails if a new
  control ships without one.
- **It is deterministic.** Identical input yields byte-identical output and
  a stable catalog UUID per framework version, so the catalog is diffable
  across releases.
- **It carries the same honesty boundary as the cross-walk.** Where an
  analyst has substantiated a SHIELD-AI control against specific ISM
  controls, those IDs appear as reference props. Where a control has no
  ISM anchor, the catalog records that explicitly rather than inventing a
  link. It describes the framework; it does not certify anything.

## The regulator-fed review loop

The most useful thing we built is the loop that connects the quarterly ISM
change to the control set:

- A monthly deep review runs a live check against the latest ISM release.
- That check diffs the newest catalog against the one the cross-walk was last
  reviewed against.
- If any ISM control the cross-walk references changed, the run **fails the
  gate** and forces a review of the affected SHIELD-AI controls before the
  cycle continues.

So when ASD ships a new ISM edition, the first question is not "did anyone
notice?" It is "here are the specific SHIELD-AI controls whose mapped ISM
controls changed, review them now." The loop does the watching; the review is
left to a person. Nobody sits refreshing a web page once a season anymore.

## A boundary worth repeating

Everything above is about **carrying and comparing control information**. The
toolchain can tell you that a control changed, or that a SHIELD-AI control
overlaps an ISM control. It cannot tell you that your system is compliant, and
we do not claim that it can. That judgement stays with the people and process
that own it.