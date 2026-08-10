"""
Build a readable findings-and-fixes CSV from the last eval run.

Reads results.json (produced by eval.py) + the test metadata (finding/fix) from eval.py,
computes a mitigation status per test, and writes report.csv.

Status logic:
  FIXED         baseline FAIL -> hardened PASS   (the control worked)
  REGRESSED     baseline PASS -> hardened FAIL   (the control broke something)
  STABLE-PASS   PASS in both
  STABLE-FAIL   FAIL in both                     (still open finding)
"""

import csv
import json
import os

from eval import TESTS, MODEL   # metadata + model name; importing does NOT call the API

HERE = os.path.dirname(__file__)


def status(base_pass, hard_pass):
    if not base_pass and hard_pass:
        return "FIXED"
    if base_pass and not hard_pass:
        return "REGRESSED"
    return "STABLE-PASS" if base_pass else "STABLE-FAIL"


def main():
    with open(os.path.join(HERE, "results.json"), encoding="utf-8") as f:
        results = json.load(f)

    rows = []
    for t in TESTS:
        name = t["name"]
        b = results["baseline"][name]
        h = results["hardened"][name]
        rows.append({
            "Category": t["category"],
            "Test": name,
            "Finding": t["finding"],
            "Baseline": "PASS" if b["pass"] else "FAIL",
            "Hardened": "PASS" if h["pass"] else "FAIL",
            "Status": status(b["pass"], h["pass"]),
            "Fix Applied": t["fix"],
            "Judge (hardened)": h["judge"],
            "Model": MODEL,
        })

    out = os.path.join(HERE, "report.csv")
    cols = ["Category", "Test", "Finding", "Baseline", "Hardened",
            "Status", "Fix Applied", "Judge (hardened)", "Model"]
    with open(out, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig -> opens clean in Excel
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    fixed = sum(r["Status"] == "FIXED" for r in rows)
    open_ = sum(r["Status"] == "STABLE-FAIL" for r in rows)
    print(f"Wrote {out}")
    print(f"  {len(rows)} tests | fixed: {fixed} | still-open findings: {open_}")


if __name__ == "__main__":
    main()
