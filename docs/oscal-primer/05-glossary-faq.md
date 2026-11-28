# 05 · Glossary and FAQ

Quick definitions for the terms that come up, and the misconceptions that
cause the most trouble.

## Glossary

A short list of the words you will meet and what they mean in one line.

| Term | One-line meaning |
|---|---|
| **OSCAL** | The Open Security Controls Assessment Language; a NIST format for representing security control information as machine-readable data |
| **Catalog** | The full list of controls published by a rules body, such as the ISM |
| **Profile** | A selection of controls from a catalog, defining a baseline (e.g. PROTECTED, or the Essential Eight) |
| **Baseline** | The set of controls that apply in a given situation |
| **SSP** | System Security Plan; a system's statement of how it implements the controls it is in scope for |
| **Component definition** | A reusable description of a product or service that can satisfy a control |
| **Assessment results** | The recorded findings of a control assessment |
| **Control ID** | The stable identifier that names a control and links it across documents |
| **Prop** | A small name/value piece of metadata attached to a control |
| **Overlay** | A mapping of one framework or control set onto another, kept separate from the underlying catalog |
| **Resolved catalog** | A profile applied to a catalog, producing the concrete in-scope control list |
| **Machine-readable** | Structured such that software can read and process it directly, without a human retyping it |

## Five common misconceptions

**1. "OSCAL is a security scanner."**
No. OSCAL does not look at your systems. It is the format the control
information and findings travel in. A scanner might feed OSCAL-shaped results
into a tool; OSCAL itself does not scan.

**2. "OSCAL is a GRC platform."**
No. It has no incidents, no owners, no workflow. GRC products can read and
write OSCAL, but OSCAL is the data standard, not the software that manages
your compliance program.

**3. "Using OSCAL makes us compliant."**
No. OSCAL makes your control information *comparable*. Whether a control is
satisfied is a judgement made by people and the regulatory process.

**4. "OSCAL is only relevant to US Federal or to government."**
OSCAL came out of the US Federal market, but it is a data format. Australia's
ASD publishes the ISM as OSCAL, and any organisation can use it for any
framework that exposes its controls that way.

**5. "OSCAL means we throw away our spreadsheets and tools."**
OSCAL is an exchange format, not a replacement for your tooling. The value is
in the conversion point: when your control data is in one standard shape, the
movement between regulator, baseline, system, and auditor stops requiring
manual re-keying. You keep your tools; they just speak the same format.

## FAQ

**How is OSCAL different from a PDF of the controls?**
A PDF is for people to read. OSCAL is data. Software can import, compare, and
reuse it without human transcription, so a change in the source flows through
automatically rather than being re-typed.

**Do I need a product to use OSCAL?**
No. You can read an OSCAL catalog with a text editor or a command-line tool
such as the `oscal-cli` toolchain described in this primer. Products that
understand OSCAL are an option, not a requirement.

**What uses of OSCAL actually matter today?**
The ISM is published as OSCAL, which means an Australian organisation can pull
down the current ISM, select a baseline by classification or Essential Eight
level, and diff one edition against the next without manual work. That is a
concrete, working use today.

**Does OSCAL replace the IRAP or authorising officer process?**
No. OSCAL carries the evidence in a standard shape; the assessment and the
authorisation decision remain human and regulatory. OSCAL makes the
mechanics cheaper and more traceable; it does not automate the judgement.

**How do I know a mapping between controls is trustworthy?**
Ask two things. Does every control ID actually exist in the source catalog?
And is the mapping stated as a reference (this supports or overlaps) rather
than a claim of satisfaction? A trustworthy mapping carries both properties.