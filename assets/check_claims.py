"""Fail if the README's hand-written numbers disagree with the studies.

The figures on this page are drawn from research.json, so they cannot drift.
The stat lines beside them are prose, and prose is where this page has gone
wrong before: it reported a persistence coefficient of 0.214 for four months
after the study had moved to 0.344, because nothing connected the two.

This is that connection for the text. Every number stated in the README is
listed here with the research.json field it has to match. If a study moves and
the page does not, the build goes red and names the line to fix.

    python3 assets/sync_results.py && python3 assets/check_claims.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "assets" / "research.json").read_text(encoding="utf-8"))
README = (ROOT / "README.md").read_text(encoding="utf-8")

mr = DATA["modern_redline"]
pe = DATA["pe_persistence"]
pd_ = DATA["partisan_divergence"]

# (what the line is about, the exact string the README must contain)
CLAIMS = [
    ("modern-redline: applications", f"{mr['n']:,} applications"),
    ("modern-redline: adjusted gap", f"{mr['adjusted_gap']:.2f}pp"),
    ("pe-persistence: beta", f"β = {pe['beta']}"),
    ("pe-persistence: ci", f"ci [{pe['ci'][0]}, {pe['ci'][1]}]"),
    ("pe-persistence: pairs", f"{pe['pairs']} pairs"),
    ("partisan-divergence: chamber-years", f"{pd_['n_chamber_years']:,} chamber-years"),
    ("partisan-divergence: median change",
     f"median +{pd_['median_change_pct']}% since {pd_['baseline_year']}"),
    ("partisan-divergence: states higher",
     f"{pd_['states_higher']} of {pd_['n_states']} states higher"),
]


def main():
    missing = [(what, want) for what, want in CLAIMS if want not in README]
    for what, want in CLAIMS:
        mark = "fail" if (what, want) in missing else "ok  "
        print(f"{mark}  {what}: {want!r}")

    if missing:
        print()
        for what, want in missing:
            print(f"README.md does not state {want!r}, which is what the "
                  f"study now reports for {what}.")
        raise SystemExit(f"{len(missing)} of {len(CLAIMS)} claims are stale")

    print(f"\nall {len(CLAIMS)} claims match the studies")


if __name__ == "__main__":
    main()
