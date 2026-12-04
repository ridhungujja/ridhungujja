"""Pull the headline numbers out of the study repos into assets/research.json.

The profile used to hardcode its own results. It reported a persistence
coefficient of 0.214 for four months after the study itself had moved to 0.344,
because nothing connected the page to the work. This script is that connection:
every number the README states about a study is read from that study's own
committed output, so the page cannot drift from the research again.

It fails loudly rather than silently. If a source file moves or a table changes
shape, the run stops with a non-zero exit and the workflow goes red, which is
the correct outcome: a stale figure is worse than a missing one.

    python3 assets/sync_results.py && python3 assets/make_assets.py
"""

import csv
import io
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

OUT = Path(__file__).parent / "research.json"
RAW = "https://raw.githubusercontent.com/ridhungujja/{repo}/main/{path}"

# Short labels for the figure. The committed table carries the full model names,
# which are too long to sit beside a 420px plot.
LADDER_LABELS = {
    "M1": "race only",
    "M2": "+ year",
    "M3": "+ borrower financials",
    "M4": "+ loan & applicant",
    "M5": "+ neighborhood",
    "M6": "+ tract FE",
    "M7": "+ lender FE",
    "M8": "+ lender & tract FE",
}


def get(repo, path):
    url = RAW.format(repo=repo, path=path)
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-sync"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8")
    except (urllib.error.HTTPError, urllib.error.URLError) as e:
        raise SystemExit(f"could not read {repo}/{path}: {e}")


def modern_redline():
    """The eight-model ladder, straight out of the committed table."""
    body = get("modern-redline", "loanlevel_output/table_models.csv")
    rows = list(csv.DictReader(io.StringIO(body)))
    if not rows:
        raise SystemExit("modern-redline: table_models.csv parsed to zero rows")

    models = []
    for row in rows:
        tag = row["model"].split()[0]
        if tag not in LADDER_LABELS:
            raise SystemExit(f"modern-redline: unexpected model tag {tag!r}")
        models.append({
            "tag": tag,
            "label": LADDER_LABELS[tag],
            "gap": float(row["gap_pp"]),
            "lo": float(row["lo_pp"]),
            "hi": float(row["hi_pp"]),
            "n": int(row["n"]),
            "clusters": int(row["clusters"]),
        })

    if len(models) != len(LADDER_LABELS):
        raise SystemExit(f"modern-redline: expected {len(LADDER_LABELS)} models, got {len(models)}")

    return {
        "models": models,
        "raw_gap": models[0]["gap"],
        "adjusted_gap": models[-1]["gap"],
        "n": models[0]["n"],
        "clusters": models[0]["clusters"],
    }


def pe_persistence():
    """The headline row of the specification table in RESULTS.md."""
    body = get("pe-firm-persistence", "RESULTS.md")

    # | **3. Mature, adjacent only - headline** | **0.344** | **0.090** | **[0.168, 0.521]** | 0.000 | **0.004** | **220** |
    num = r"\*{0,2}([\d.−-]+)\*{0,2}"
    pattern = (
        r"\|\s*\*\*3\.[^|]*headline\*\*\s*\|\s*" + num + r"\s*\|\s*" + num +
        r"\s*\|\s*\*{0,2}\[([^\]]+)\]\*{0,2}\s*\|[^|]*\|\s*" + num + r"\s*\|\s*" + num + r"\s*\|"
    )
    m = re.search(pattern, body)
    if not m:
        raise SystemExit("pe-firm-persistence: could not find the headline row in RESULTS.md")

    lo, hi = (p.strip().replace("−", "-") for p in m.group(3).split(","))
    return {
        "beta": float(m.group(1)),
        "se": float(m.group(2)),
        "ci": [float(lo), float(hi)],
        "p_boot": float(m.group(4)),
        "pairs": int(float(m.group(5))),
    }


def main():
    # Deliberately no timestamp field. The previous pipeline stamped the date
    # into its data file, so `git add` always found a diff and main collected a
    # bot commit a day whether or not a number had actually moved.
    data = {
        "modern_redline": modern_redline(),
        "pe_persistence": pe_persistence(),
    }
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")

    mr, pe = data["modern_redline"], data["pe_persistence"]
    print(f"modern-redline: raw {mr['raw_gap']:.2f}pp -> adjusted {mr['adjusted_gap']:.2f}pp "
          f"over {len(mr['models'])} models, n={mr['n']:,}")
    print(f"pe-persistence: beta {pe['beta']} [{pe['ci'][0]}, {pe['ci'][1]}], n={pe['pairs']}")


if __name__ == "__main__":
    main()
