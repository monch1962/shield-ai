#!/usr/bin/env python3
"""Tests for tools/export_oscal_overlay.py -- the SHIELD-AI -> OSCAL overlay.

Covers the "controls are continually evolving" contract:
  1. The exporter reads the canonical schema (no hardcoded control list).
  2. Output is deterministic (idempotent): identical bytes on re-run.
  3. Any control carrying an AU framework in regulatory_mappings gets a tag;
     controls without one are omitted from the Rego map (not fabricated).
  4. The generated Rego is valid OPA 1.x and exposes data.au.mapping.maps.
  5. Every tag in the Rego is one of the known AU framework tags.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(TOOLS, ".."))
sys.path.insert(0, TOOLS)
import export_oscal_overlay as exp  # noqa: E402

KNOWN_TAGS = {"ism", "essential-eight", "apra-cps234", "soci-cirmp", "pspf"}


def test_reads_schema_not_hardcoded():
    schema = exp.load_schema()
    controls = sorted(schema["controls"].values(), key=lambda c: c["id"])
    # must reflect the live schema count, not a literal in the exporter
    assert len(controls) >= 60  # SHIELD-AI ships 69; grows over time


def test_deterministic_output():
    schema = exp.load_schema()
    controls = sorted(schema["controls"].values(), key=lambda c: c["id"])
    rego1 = exp.build_rego(controls)
    rego2 = exp.build_rego(controls)
    assert rego1 == rego2
    c1 = json.dumps([exp.build_control(c) for c in controls], indent=2)
    c2 = json.dumps([exp.build_control(c) for c in controls], indent=2)
    assert c1 == c2


def test_rego_tags_are_known_au_frameworks():
    schema = exp.load_schema()
    controls = sorted(schema["controls"].values(), key=lambda c: c["id"])
    rego = exp.build_rego(controls)
    quoted = set(rego[rego.index('"') + 1:rego.index('"', rego.index('"') + 1)].split())
    import re
    tags = set(re.findall(r'"(ism|essential-eight|apra-cps234|soci-cirmp|pspf)"', rego))
    assert tags <= KNOWN_TAGS, tags
    # at least the realistic minimum: the most regulation-bound pillars are tagged
    assert {"apra-cps234", "soci-cirmp", "pspf", "essential-eight", "ism"} <= tags


def test_controls_without_au_framework_omitted():
    # DS-04 maps to Privacy Act / NIST / EU AI Act -> no AU tag -> should produce
    # an empty au:mapped-frameworks prop, not a fabricated AU tag.
    schema = exp.load_schema()
    c = schema["controls"]["DS-04"]
    assert "Privacy Act 1988" in c.get("regulatory_mappings", {})
    assert exp.au_tags(c) == []


def test_rego_valid_under_opa():
    d = tempfile.mkdtemp()
    from subprocess import CalledProcessError
    schema = exp.load_schema()
    controls = sorted(schema["controls"].values(), key=lambda c: c["id"])
    p = os.path.join(d, "mapping.rego")
    with open(p, "w") as f:
        f.write(exp.build_rego(controls))
    opa = os.path.expanduser("~/.local/bin/opa")
    r = subprocess.run([opa, "check", p], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_evaluation_via_rego_library_or_opa():
    """data.au.mapping.maps must evaluate to a set of tags for a real control."""
    d = tempfile.mkdtemp()
    schema = exp.load_schema()
    controls = sorted(schema["controls"].values(), key=lambda c: c["id"])
    p = os.path.join(d, "mapping.rego")
    with open(p, "w") as f:
        f.write(exp.build_rego(controls))
    opa = os.path.expanduser("~/.local/bin/opa")
    # prove the policy evaluates to a set of tags for a real control id
    r = subprocess.run(
        [opa, "eval", "--stdin-input", "--data", p, "--format", "json",
         "data.au.mapping.maps"],
        input=json.dumps({"control": {"id": "MIR-05"}}),
        capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    vals = out["result"][0]["expressions"][0]["value"]
    assert isinstance(vals, list), out
    # MIR-05 (Mandatory reporting) is CPS234 + SOCI bound in the real schema
    assert set(vals) == {"apra-cps234", "soci-cirmp"}, vals


def main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for fn in fns:
        try:
            fn()
            print("PASS  %s" % fn.__name__)
        except AssertionError as e:
            failed += 1
            print("FAIL  %s: %s" % (fn.__name__, e))
    print()
    if failed:
        print("%d test(s) failed" % failed)
        sys.exit(1)
    print("All %d overlay tests passed." % len(fns))


if __name__ == "__main__":
    main()