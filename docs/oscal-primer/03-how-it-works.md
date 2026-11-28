# 03 · How OSCAL works

This page walks through the movement from a big control list to a satisfied
control, and shows three small OSCAL snippets along the way. Each snippet is
trimmed to the parts that matter so you can read the shape without the
full schema.

## The movement

There are three stages, and each is a different OSCAL model.

1. **Catalog** holds the full list of controls: the regulators set.
2. **Profile** selects the controls that apply to a situation: the baseline.
3. **System Security Plan (SSP)** records how a real system meets the controls
   it is in scope for.

Think of it as: *what exists* (catalog), *what applies* (profile), *what we
did about it* (SSP). The three share the same control IDs, which is the whole
point. A control keeps its identity from the publisher through to your
evidence, so a human never has to reconcile "control 12 in the PDF" against
"control 12 in my spreadsheet" against "control 12 in the audit tool".

One ID, everywhere. That is the spine.

## Example 1 · A control in the catalog

A catalog is a list of controls, each with an ID, a title, and a statement.
This is a trimmed ISM-style entry:

```json
{
  "id": "ism-1405",
  "title": "A centralised event logging facility is implemented",
  "parts": [
    { "name": "statement", "prose": "A centralised event logging facility is implemented." }
  ],
  "props": [
    { "name": "label", "value": "PROTECTED" }
  ]
}
```

What to notice:

- The **ID** (`ism-1405`) is stable and unique. Every other document refers to
  this control by this ID.
- The **title** is the human sentence.
- The **parts** carry the regulatory statement the control makes.
- **Props** are small name/value pairs that carry extra meaning, such as which
  classification the control applies to.

## Example 2 · A profile chooses a baseline

A profile says: "for (this situation), these controls apply." It does not
re-write the controls; it points at them by ID. A PROTECTED baseline profile
is essentially a list of references into the catalog:

```json
{
  "id": "prof-protected",
  "title": "ISM PROTECTED baseline",
  "imports": [
    {
      "href": "#ism-catalog",
      "include-controls": [
        { "with-ids": ["ism-1405", "ism-1983", "ism-1984"] }
      ]
    }
  ]
}
```

What to notice:

- The profile **imports** the catalog and selects a subset by `with-ids`.
- It does not copy the control text. It references the catalog by ID.
- Because the reference is by ID, two profiles for different classifications
  can share one catalog without duplicating anything.

## Example 3 · An SSP says what the system does

The System Security Plan records implementation and assessment against the
controls the profile made in scope.

```json
{
  "id": "ssp-myapp",
  "system-id": "myapp-prod",
  "implemented-requirements": [
    {
      "control-id": "ism-1405",
      "statements": [
        {
          "statement-id": "statement-1",
          "by-components": [
            {
              "component-uuid": "syslog-collector",
              "description": "All agent and model-call events are sent to the central logger."
            }
          ]
        }
      ]
    }
  ]
}
```

What to notice:

- The SSP names the **control ID** it is responding to.
- It says **which component** produces the evidence (here a log collector).
- It carries a plain-English **description** of how the control is met.

## What this buys you

Because the catalog, profile, and SSP all use the same control IDs:

- A change to the catalog (a new ISM edition) flows straight to your page of
  results. You can ask "which controls I reference changed?" with a computer
  answering instead of a person reading.
- The baseline you selected stays traceable: every control in your SSP can be
  traced back to the profile that made it in scope, and to the catalog that
  defined it.
- Your evidence is machine-comparable, so an assessor's findings and your
  system plan no longer need manual reconciliation.

## The boundary, once more

These snippets show a *format*. Nothing here evaluates whether the logger
actually works, whether the evidence is true, or whether the control is
satisfied. OSCAL carries the claims and the evidence; people and the
regulatory process make the call. It is the same line every time, because it
is the line that matters. A format that records an implementation is not the
same thing as a judgement that the implementation is good enough, and the
distinction between the two is where the real work of assessment happens.

Format and judgement. Do not blur them.