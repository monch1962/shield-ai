"""Shared AU-framework vocabulary for the SHIELD-AI OSCAL exporters.

Both `export_oscal_overlay.py` (the thin SHIELD-AI -> ISM/OSCAL overlay) and
`export_oscal_catalog.py` (the full NIST OSCAL catalog) map a control's own
`regulatory_mappings` keys to the oscal-cli `au:*` prop vocabulary. That
mapping used to be duplicated in each exporter; this module is the single
source of truth so the overlay and the catalog can never disagree about
which AU framework a control maps to.

Deriving tags from the framework's own committed mappings is legitimate;
this module never invents a framework a control does not claim.
"""
import sys
import os

# Allow running as a script from tools/ or via the Makefile from repo root.
if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(__file__))

# AU framework key (as it appears in a control's regulatory_mappings) -> tag.
# Each tag matches the oscal-cli au_mapping vocabulary so `oscal-cli map`
# renders them as mapped_frameworks. Order matters for stable output.
FRAMEWORK_TAGS = {
    "APRA CPS 234": "apra-cps234",
    "SOCI Act": "soci-cirmp",
    "PSPF": "pspf",
    "ISM": "ism",
    "Essential Eight": "essential-eight",
}

# AU framework -> the au:regulator namespace oscal-cli already understands.
REGULATORS = {
    "APRA CPS 234": "apra",
    "SOCI Act": "cisc",
    "PSPF": "home-affairs",
    "ISM": "asd",
    "Essential Eight": "asd",
}


def au_tags(control):
    """Sorted AU framework tags a control maps to, from its regulatory_mappings."""
    keys = list(control.get("regulatory_mappings", {}).keys())
    return sorted({FRAMEWORK_TAGS[k] for k in keys if k in FRAMEWORK_TAGS})


def au_regulators(control):
    """Sorted regulator namespaces for the frameworks a control maps to."""
    return sorted({REGULATORS[k] for k in control.get("regulatory_mappings", {})
                   if k in REGULATORS})