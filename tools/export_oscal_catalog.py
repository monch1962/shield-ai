#!/usr/bin/env python3
"""SHIELD-AI(TM) -> NIST OSCAL catalog exporter
==============================================
Reads the canonical SHIELD-AI control schema (assets/shield-ai-control-schema.json)
and emits a full NIST OSCAL catalog document (data/shield-ai-catalog.json) that
oscal-cli can consume directly:

  oscal-cli validate --file data/shield-ai-catalog.json
  oscal-cli matrix --irap --catalog data/shield-ai-catalog.json

Catalog shape (real OSCAL, exercising oscal-cli's nested-groups ingest):

  catalog
    uuid                deterministic sha256 -> v4 (see below)
    metadata            title + version from the schema meta
    groups              one per pillar (in canonical pillar order)
      title             "<ID>: <Pillar name>"
      controls          the pillar's controls, sorted by id
        id, title
        props           au:regulator / au:mapped-frameworks (from each
                        control's own regulatory_mappings), shield:pillar,
                        and either shield:ism-ids (analyst-filled oscal_ids
                        carried as reference props) or
                        shield:no-direct-ism-anchor:true (never a fabricated
                        ISM link -- the no-anchor marker is the honest move)
        parts           [{"name": "statement", "prose": objective}] so the
                        IRAP matrix renderer can show the statement text

Evolution-safe by construction (same discipline as export_oscal_overlay.py):

  - the exporter reads the LIVE schema; no control list is hardcoded, so
    adding/removing controls changes the catalog with zero code changes;
  - output is deterministic (sorted ids, canonical pillar order) and
    idempotent: two runs are byte-identical, so the CI freshness gate can
    diff the committed file against a fresh export;
  - the UUID is a deterministic function of (framework, version): identical
    inputs always yield the same catalog uuid, so a catalog is checksummable
    and diffable across framework versions.

Regeneration wiring (every control change must re-run this):

  make oscal-catalog     # or: python3 tools/export_oscal_catalog.py
  make check             # the full gate chain includes it (freshness check)

Usage:
  python3 tools/export_oscal_catalog.py            # emit data/shield-ai-catalog.json
  python3 tools/export_oscal_catalog.py --out TMP  # emit to a path (tests)
"""
import hashlib
import json
import os
import sys

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
SCHEMA_PATH = os.path.join(REPO_ROOT, "assets", "shield-ai-control-schema.json")
CATALOG_PATH = os.path.join(REPO_ROOT, "data", "shield-ai-catalog.json")

# AU framework key (as it appears in a control's regulatory_mappings) -> tag,
# matching the overlay exporter's vocabulary so catalog and overlay agree.
FRAMEWORK_TAGS = {
    "APRA CPS 234": "apra-cps234",
    "SOCI Act": "soci-cirmp",
    "PSPF": "pspf",
    "ISM": "ism",
    "Essential Eight": "essential-eight",
}

REGULATORS = {
    "APRA CPS 234": "apra",
    "SOCI Act": "cisc",
    "PSPF": "home-affairs",
    "ISM": "asd",
    "Essential Eight": "asd",
}


def load_schema(path=SCHEMA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def au_tags(control):
    """Sorted AU framework tags a control maps to, from its regulatory_mappings."""
    keys = list(control.get("regulatory_mappings", {}).keys())
    return sorted({FRAMEWORK_TAGS[k] for k in keys if k in FRAMEWORK_TAGS})


def au_regulators(control):
    return sorted({REGULATORS[k] for k in control.get("regulatory_mappings", {})
                   if k in REGULATORS})


def build_control(control):
    """One OSCAL control: id, title, props (AU + shield namespaces), parts
    (statement = the control's objective, which the IRAP matrix reads)."""
    props = []
    regs = au_regulators(control)
    if regs:
        props.append({"name": "au:regulator", "value": ", ".join(regs)})
    tags = au_tags(control)
    if tags:
        props.append({"name": "au:mapped-frameworks", "value": ", ".join(tags)})
    props.append({"name": "shield:pillar", "value": control.get("pillar", "")})
    ism_ids = [o.get("ism_id") for o in control.get("oscal_ids", []) if o.get("ism_id")]
    if ism_ids:
        # Analyst-filled ISM substantiation, carried as a reference prop --
        # a link the analyst recorded, NOT a claim of equivalence.
        props.append({"name": "shield:ism-ids", "value": ", ".join(sorted(set(ism_ids)))})
    else:
        # No ISM anchor: record the gap honestly instead of forcing a
        # nearest-guess link that an assessor could dismantle.
        props.append({"name": "shield:no-direct-ism-anchor", "value": "true"})
    parts = []
    objective = (control.get("objective") or "").strip()
    if objective:
        parts.append({"name": "statement", "prose": objective})
    return {"id": control["id"], "title": control["title"], "props": props, "parts": parts}


def build_groups(schema):
    """One group per pillar, in canonical pillar order, controls sorted by id."""
    controls = schema["controls"]
    groups = []
    for abbrev, info in sorted(schema["pillars"].items(), key=lambda kv: kv[1].get("order", 99)):
        members = sorted(
            (c for c in controls.values() if c.get("pillar") == abbrev),
            key=lambda c: c["id"],
        )
        groups.append({
            "title": "%s: %s" % (abbrev, info.get("name", abbrev)),
            "controls": [build_control(c) for c in members],
        })
    return groups


def catalog_uuid(version):
    """Deterministic v4-conforming UUID from the framework identity.

    sha256 of the stable identity (framework + version), truncated to 16
    bytes, with version-4 and RFC 4122 variant bits set -- the same
    derivation oscal-cli's ssp uses, so identical inputs yield identical
    bytes and a catalog is diffable across framework versions.
    """
    digest = hashlib.sha256(("SHIELD-AI|%s" % version).encode("utf-8")).digest()[:16]
    digest = bytearray(digest)
    digest[6] = (digest[6] & 0x0F) | 0x40  # version 4
    digest[8] = (digest[8] & 0x3F) | 0x80  # RFC 4122 variant
    h = digest.hex()
    return "%s-%s-%s-%s-%s" % (h[0:8], h[8:12], h[12:16], h[16:20], h[20:32])


def build_catalog(schema):
    meta = schema.get("meta", {})
    return {
        "catalog": {
            "uuid": catalog_uuid(meta.get("version", "unknown")),
            "metadata": {
                "title": "%s (%s)" % (meta.get("framework", "SHIELD-AI"),
                                      meta.get("description", "")),
                "version": meta.get("version", ""),
            },
            "groups": build_groups(schema),
        }
    }


def main():
    out = CATALOG_PATH
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    schema = load_schema()
    doc = build_catalog(schema)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(json.dumps(doc, indent=2) + "\n")

    n_controls = sum(len(g["controls"]) for g in doc["catalog"]["groups"])
    n_anchored = sum(
        1 for g in doc["catalog"]["groups"] for c in g["controls"]
        if any(p["name"] == "shield:ism-ids" for p in c["props"])
    )
    n_noanchor = n_controls - n_anchored
    print("Generated: %s" % out)
    print("Controls: %d (%d with analyst ISM ids, %d no-direct-anchor) in %d pillar groups"
          % (n_controls, n_anchored, n_noanchor, len(doc["catalog"]["groups"])))
    print("Catalog uuid: %s (deterministic for SHIELD-AI %s)"
          % (doc["catalog"]["uuid"], schema.get("meta", {}).get("version", "?")))


if __name__ == "__main__":
    main()
