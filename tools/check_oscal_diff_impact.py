#!/usr/bin/env python3
"""
SHIELD-AI(TM) OSCAL diff impact reporter
========================================
Wires the OSCAL-for-Australia quarterly ISM diff into the SHIELD-AI control
set: when an ISM control is added / removed / changed between two releases
(the `oscal-cli diff --format json` output), report which SHIELD-AI controls
are affected through the analyst cross-walk (data/ism_crosswalk.json).

This turns "the ISM changed quarterly" into "your AI controls' evidence changed"
-- the exact payoff the Six-Hat analysis identified for linking SHIELD-AI to
the OSCAL spine.

Usage:
  oscal-cli diff --old A.json --new B.json --format json > ism_diff.json
  python3 tools/check_oscal_diff_impact.py ism_diff.json [--exit-nonzero]
  python3 tools/check_oscal_diff_impact.py ism_diff.json --strict  # fail on any impact

Reading a diff from stdin:
  oscal-cli diff ... --format json | python3 tools/check_oscal_diff_impact.py -
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
CROSSWALK_PATH = os.path.join(REPO_ROOT, "data", "ism_crosswalk.json")
OSCAL_CLI = os.path.expanduser("~/Projects/oscal-cli/bin/oscal-cli")


def load_crosswalk(path=CROSSWALK_PATH):
    """control id -> {ism_id: note} from the analyst cross-walk."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    result = {}
    for row in data.get("crosswalk", []):
        result[row["control"]] = set(row.get("ism_ids", []))
    return result


def load_reviewed_release(path=CROSSWALK_PATH):
    """The ISM release the cross-walk was last reviewed against, or None."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    rel = (data.get("meta") or {}).get("last_reviewed_ism_release")
    return rel or None


def load_diff(path):
    if path == "-":
        return json.load(sys.stdin)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def impact(diff_doc, crosswalk):
    """Return {change_kind: [control_id, ...]} of SHIELD-AI controls affected.

    A SHIELD-AI control is affected by a release if any ISM control it is
    cross-walked to appears in that release's added / removed / changed list.
    """
    changed_ism = {
        k: set(diff_doc.get(k) or []) for k in ("added", "removed", "changed")
    }
    from collections import defaultdict
    by_kind = defaultdict(set)
    for cid, ism_ids in crosswalk.items():
        for kind, ism_set in changed_ism.items():
            if ism_ids & ism_set:
                by_kind[kind].add(cid)
    return {k: sorted(v) for k, v in by_kind.items()}


def render(diff_doc, crosswalk):
    lines = []
    imp = impact(diff_doc, crosswalk)
    total = sum(len(v) for v in imp.values())
    lines.append("SHIELD-AI controls affected by this ISM release diff: %d" % total)
    for kind in ("added", "removed", "changed"):
        affected = imp.get(kind, [])
        changes = diff_doc.get(kind) or []
        if affected:
            lines.append("  [%s] %d ISM controls touched %d SHIELD-AI control(s):"
                         % (kind, len(changes), len(affected)))
            for cid in affected:
                isms = sorted(set(crosswalk.get(cid, ())) & set(changes))
                lines.append("      %-7s <- %s" % (cid, ", ".join(isms)))
    if total == 0:
        lines.append("  (no SHIELD-AI control is cross-walked to a changed ISM control)")
    return "\n".join(lines)


def run_live(class_, oc=OSCAL_CLI):
    """Fetch reviewed + latest IM catalogues via oscal-cli and diff them.

    Returns the oscal-cli diff --format json document.
    """
    if not os.path.exists(oc):
        raise SystemExit(f"oscal-cli not found at {oc} -- set --oc or build it first")
    reviewed = load_reviewed_release()
    if not reviewed:
        # No reviewed release recorded: there is nothing to delta against, so
        # the gate cannot fire yet. Treat as a baseline snapshot (no impact).
        return {"added": [], "removed": [], "changed": [], "total": 0, "reviewed": None}
    tmp = tempfile.mkdtemp(prefix="ism-live-")
    try:
        old_dir = os.path.join(tmp, "old")
        new_dir = os.path.join(tmp, "new")
        subprocess.run([oc, "fetch", "--classification", class_,
                        "--version", reviewed, "--out", old_dir],
                       check=True, capture_output=True)
        subprocess.run([oc, "fetch", "--classification", class_,
                        "--out", new_dir],
                       check=True, capture_output=True)
        old_file = os.path.join(old_dir, reviewed,
                                f"ISM_{class_.upper()}-baseline-resolved-profile_catalog.json")
        new_file = os.path.join(new_dir,
                                f"ISM_{class_.upper()}-baseline-resolved-profile_catalog.json")
        r = subprocess.run([oc, "diff", "--old", old_file, "--new", new_file, "--format", "json"],
                           check=True, capture_output=True, text=True)
        return json.loads(r.stdout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def set_reviewed(release, path=CROSSWALK_PATH):
    """Record the ISM release the cross-walk was reviewed against."""
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    doc.setdefault("meta", {})["last_reviewed_ism_release"] = release
    with open(path, "w") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("diff", nargs="?", default=None,
                    help="oscal-cli diff --format json output, or - for stdin")
    ap.add_argument("--strict", action="store_true",
                    help="exit non-zero if any SHIELD-AI control is affected")
    ap.add_argument("--live", action="store_true",
                    help="fetch reviewed+latest ISM via oscal-cli, diff, and gate (no diff arg)")
    ap.add_argument("--classification", default="PROTECTED",
                    help="ISM classification baseline for --live (default PROTECTED)")
    ap.add_argument("--oc", default=OSCAL_CLI, help="path to the oscal-cli binary")
    ap.add_argument("--set-reviewed", metavar="RELEASE",
                    help="record the reviewed ISM release in the cross-walk meta and exit")
    args = ap.parse_args()

    if args.set_reviewed:
        set_reviewed(args.set_reviewed)
        print("recorded reviewed ISM release: %s" % args.set_reviewed)
        return

    cw = load_crosswalk()

    if args.live:
        d = run_live(args.classification, args.oc)
        print("live  reviewed=%s diff_total=%d" % (
            load_reviewed_release(), d.get("total")))
    else:
        if args.diff is None:
            ap.error("diff argument required unless --live is used")
        d = load_diff(args.diff)

    out = render(d, cw)
    print(out)
    if args.strict:
        total = sum(len(v) for v in impact(d, cw).values())
        if total > 0:
            print("\n[STRICT] %d SHIELD-AI control(s) affected -- gate failed." % total)
            sys.exit(1)
        print("\n[STRICT] no SHIELD-AI control affected -- gate passed.")


if __name__ == "__main__":
    main()