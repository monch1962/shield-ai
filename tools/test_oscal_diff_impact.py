#!/usr/bin/env python3
"""Tests for tools/check_oscal_diff_impact.py -- the SHIELD-AI <-> OSCAL diff.

Covers:
  1. A changed ISM control that a SHIELD-AI control is cross-walked to flags
     that control as affected.
  2. Controls not cross-walked to a changed ISM control are NOT flagged.
  3. The strict gate exits non-zero on any impact.
  4. Cross-walk integrity: every ism_id in data/ism_crosswalk.json exists in
     the real ASD ISM OSCAL catalogue (fetched, cached at /tmp/ism_full.json;
     skipped cleanly if the catalogue is unavailable so offline runs still pass).
"""
import json
import os
import subprocess
import sys
import tempfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(TOOLS, ".."))
sys.path.insert(0, TOOLS)
import check_oscal_diff_impact as di  # noqa: E402

SAMPLE_DIFF = {
    "added": ["ism-new1"],
    "removed": ["ism-gone"],
    "changed": ["ism-1405", "ism-1636", "ism-totally-unrelated"],
    "added_count": 1,
    "removed_count": 1,
    "changed_count": 3,
    "total": 5,
}

CROSSWALK = {
    "MIR-01": {"ism-1405"},          # matches 'changed'
    "DS-01": {"ism-0009", "ism-1636"},  # matches 'changed'
    "GRM-01": {"ism-principle-gov-01"},  # no match -> must NOT be flagged
}


def test_affected_controls_detected():
    imp = di.impact(SAMPLE_DIFF, CROSSWALK)
    # MIR-01 and DS-01 both cross ISM controls in 'changed'
    assert "MIR-01" in imp["changed"]
    assert "DS-01" in imp["changed"]
    # GRM-01 cross-walks nothing in this diff -> not present in any bucket
    for v in imp.values():
        assert "GRM-01" not in v, imp


def test_no_false_positive_on_unrelated_change():
    imp = di.impact(SAMPLE_DIFF, CROSSWALK)
    # ism-totally-unrelated is changed but no SHIELD-AI control references it
    assert "changed" not in imp or "GRM-01" not in imp["changed"]


def test_null_diff_lists_no_crash():
    """oscal-cli diff --format json emits null (not []) for empty change sets
    when the reviewed release equals the latest; the reporter must not crash."""
    d = {"added": None, "removed": None, "changed": None,
         "added_count": 0, "removed_count": 0, "changed_count": 0, "total": 0}
    imp = di.impact(d, CROSSWALK)
    assert all(v == [] for v in imp.values())
    rendered = di.render(d, CROSSWALK)
    assert "affected by this ISM release diff: 0" in rendered


def test_reviewed_release_roundtrip():
    spot = os.path.join(tempfile.mkdtemp(), "cw.json")
    with open(spot, "w") as f:
        json.dump({"meta": {"last_reviewed_ism_release": "v2026.06.18"},
                   "crosswalk": []}, f)
    assert di.load_reviewed_release(spot) == "v2026.06.18"
    di.set_reviewed("v2026.09.4", spot)
    assert di.load_reviewed_release(spot) == "v2026.09.4"
    # meta is preserved, crosswalk untouched
    with open(spot) as f:
        doc = json.load(f)
    assert doc["crosswalk"] == []
    assert doc["meta"]["last_reviewed_ism_release"] == "v2026.09.4"


def test_strict_gate_exits_nonzero():
    d = tempfile.mkdtemp()
    diff_path = os.path.join(d, "diff.json")
    with open(diff_path, "w") as f:
        json.dump(SAMPLE_DIFF, f)
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "check_oscal_diff_impact.py"),
                        diff_path, "--strict"],
                       capture_output=True, text=True)
    assert r.returncode != 0, r.stdout
    assert "gate failed" in r.stdout


def test_no_impact_strict_passes():
    d = tempfile.mkdtemp()
    diff_path = os.path.join(d, "diff.json")
    with open(diff_path, "w") as f:
        json.dump({"added": [], "removed": [], "changed": ["ism-nobody-links"], "total": 1}, f)
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "check_oscal_diff_impact.py"),
                        diff_path, "--strict"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_crosswalk_ids_exist_in_real_ism():
    cat = "/tmp/ism_full.json"
    if not os.path.exists(cat):
        print("SKIP  test_crosswalk_ids_exist_in_real_ism (catalogue not cached)")
        return
    cw_path = os.path.join(ROOT, "data", "ism_crosswalk.json")
    if not os.path.exists(cw_path):
        print("SKIP  test_crosswalk_ids_exist_in_real_ism (no cross-walk)")
        return
    with open(cat) as f:
        doc = json.load(f)
    real = set()

    def walk(groups):
        for g in groups:
            for c in g.get("controls", []):
                real.add(c["id"])
            walk(g.get("groups", []))
    walk(doc["catalog"].get("groups", []))
    with open(cw_path) as f:
        cw = json.load(f)
    missing = []
    for row in cw.get("crosswalk", []):
        for ism in row.get("ism_ids", []):
            if ism not in real:
                missing.append((row["control"], ism))
    assert not missing, "cross-walk references ISM ids absent from the real catalogue: %s" % missing


def main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = []
    for fn in fns:
        try:
            fn()
            print("PASS  %s" % fn.__name__)
        except SystemExit:
            raise
        except AssertionError as e:
            failed.append(fn.__name__)
            print("FAIL  %s: %s" % (fn.__name__, e))
    print()
    if failed:
        print("%d test(s) failed: %s" % (len(failed), ", ".join(failed)))
        sys.exit(1)
    print("All %d diff-impact tests passed." % len(fns))


if __name__ == "__main__":
    main()