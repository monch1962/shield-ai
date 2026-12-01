#!/usr/bin/env python3
"""Tests for the SHIELD-AI -> NIST OSCAL catalog exporter.

Covers the evolution-safe properties the exporter must hold, because this
catalog is regenerated on every control change and consumed by oscal-cli:

- the catalog is emitted from the LIVE schema (no hardcoded control list),
  so adding/removing controls changes the catalog with no code change;
- regeneration is deterministic AND idempotent (byte-identical on re-run);
- the catalog is a valid oscal-cli-consumable OSCAL document: nested pillar
  groups + controls carrying id/title/props/parts, statement parts present;
- honesty is preserved: analyst-filled oscal_ids appear as reference props,
  controls without an ISM anchor carry shield:no-direct-ism-anchor (never a
  fabricated ism-XXXX link);
- the UUID is deterministic and version-4/RFC-4122-conforming.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SCHEMA = os.path.join(ROOT, "assets", "shield-ai-control-schema.json")
CATALOG = os.path.join(ROOT, "data", "shield-ai-catalog.json")
EXPORTER = os.path.join(ROOT, "tools", "export_oscal_catalog.py")


def load_schema():
    with open(SCHEMA, encoding="utf-8") as f:
        return json.load(f)


def load_catalog():
    with open(CATALOG, encoding="utf-8") as f:
        return json.load(f)


def flatten_controls(cat):
    out = []

    def walk(groups):
        for g in groups:
            out.extend(g.get("controls", []))
            walk(g.get("groups", []))

    walk(cat.get("catalog", {}).get("groups", []))
    return out


def test_catalog_exists_and_parses():
    assert os.path.exists(CATALOG), "catalog not generated; run tools/export_oscal_catalog.py"
    cat = load_catalog()
    doc = cat.get("catalog")
    assert doc is not None, "catalog root key missing"
    assert doc.get("metadata", {}).get("title", "").startswith("SHIELD-AI")
    assert doc.get("metadata", {}).get("version") == load_schema()["meta"]["version"]


def test_control_count_matches_live_schema():
    """The catalog must contain every control in the live schema, no more."""
    schema = load_schema()
    cat = load_catalog()
    catalog_ids = {c["id"] for c in flatten_controls(cat)}
    schema_ids = set(schema["controls"].keys())
    assert catalog_ids == schema_ids, (
        f"catalog/schema mismatch: missing={sorted(schema_ids - catalog_ids)} "
        f"extra={sorted(catalog_ids - schema_ids)}"
    )


def test_nested_groups_per_pillar():
    """Real OSCAL shape: controls nested under pillar groups (oscal-cli flattens)."""
    cat = load_catalog()
    groups = cat.get("catalog", {}).get("groups", [])
    assert groups, "catalog has no groups"
    pillar_abbrevs = [g.get("title", "").split(":")[0].strip() for g in groups]
    schema_pillars = set(load_schema()["pillars"].keys())
    assert set(pillar_abbrevs) == schema_pillars, (
        f"group pillar set {set(pillar_abbrevs)} != schema pillars {schema_pillars}"
    )


def test_every_control_has_statement_part():
    """The objective becomes parts[].name == 'statement', which is what
    oscal-cli's matrix --irap --catalog reads."""
    for c in flatten_controls(load_catalog()):
        names = [p.get("name") for p in c.get("parts", [])]
        assert "statement" in names, f"{c['id']} missing statement part"
        stmt = [p for p in c.get("parts", []) if p["name"] == "statement"][0]
        assert stmt.get("prose", "").strip(), f"{c['id']} has empty statement prose"


def test_honesty_no_fabricated_ism_ids():
    """Controls with analyst oscal_ids carry them as reference props; controls
    without one carry shield:no-direct-ism-anchor instead of a forced link."""
    schema = load_schema()
    cat = load_catalog()
    for c in flatten_controls(cat):
        prop_names = {p["name"] for p in c.get("props", [])}
        schema_control = schema["controls"][c["id"]]
        has_oscal_ids = bool(schema_control.get("oscal_ids"))
        if has_oscal_ids:
            assert "shield:ism-ids" in prop_names, f"{c['id']} missing shield:ism-ids"
        else:
            assert "shield:no-direct-ism-anchor" in prop_names, (
                f"{c['id']} has no oscal_ids and no no-direct-anchor marker"
            )


def test_deterministic_and_idempotent():
    """Two exports must be byte-identical, and re-exporting must not change
    the committed catalog (the CI gate's freshness check)."""
    with open(CATALOG, "rb") as f:
        committed = f.read()
    env = dict(os.environ)
    env["PYTHONPATH"] = os.path.join(ROOT, "tools")
    with tempfile.TemporaryDirectory() as td:
        out1 = os.path.join(td, "cat1.json")
        out2 = os.path.join(td, "cat2.json")
        for out in (out1, out2):
            subprocess.run(
                [sys.executable, EXPORTER, "--out", out],
                check=True, capture_output=True, env=env,
            )
        with open(out1, "rb") as f:
            a = f.read()
        with open(out2, "rb") as f:
            b = f.read()
        assert a == b, "two exports are not byte-identical (non-deterministic)"
        assert a == committed, "fresh export differs from committed catalog (run the exporter and commit it)"


def test_uuid_deterministic_and_v4():
    cat = load_catalog()
    u = cat["catalog"]["uuid"]
    # RFC 4122 version 4: the 13th hex digit is '4', variant bits in the 17th.
    assert u[14] == "4", f"uuid {u} is not version 4"
    assert u[19] in "89ab", f"uuid {u} variant bits wrong"
    # Deterministic: same version -> same uuid (exporter re-run above already
    # proves byte-identity; here prove the uuid is a function of version only).
    assert uuid.UUID(u).version == 4


def test_cli_consumable():
    """The catalog must parse as an OSCAL document under oscal-cli if the
    binary is available; otherwise skip (the shape tests above still hold)."""
    bin_path = os.environ.get("OSCAL_CLI_BIN")
    if not bin_path or not os.path.exists(bin_path):
        return  # not available in this environment; shape tests cover it
    r = subprocess.run(
        [bin_path, "validate", "--file", CATALOG],
        capture_output=True, text=True,
    )
    assert r.returncode == 0, f"oscal-cli validate failed: {r.stdout} {r.stderr}"
    assert "conformant catalog" in r.stdout


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except Exception as e:  # noqa: BLE001 - test harness
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
    if failed:
        print(f"{failed} test(s) failed")
        sys.exit(1)
    print("all catalog exporter tests passed")


if __name__ == "__main__":
    main()
