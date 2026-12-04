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
import hashlib
import io
import json
import re
import statistics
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


# Every file read in a run, with the git blob hash of the exact bytes that were
# read. The README's provenance fold prints these, so any claim on the page can
# be checked against its source with `git hash-object` and nothing else.
SOURCES = []


def blob_sha(raw):
    """The git blob SHA-1 of these bytes, the same value `git hash-object` gives.

    Computed from what was downloaded rather than asked of the API, so it costs
    no extra request, needs no token, and is verifiable by the reader.
    """
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(raw))
    h.update(raw)
    return h.hexdigest()


def get(repo, path, *, takes):
    url = RAW.format(repo=repo, path=path)
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-sync"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
    except (urllib.error.HTTPError, urllib.error.URLError) as e:
        raise SystemExit(f"could not read {repo}/{path}: {e}")
    SOURCES.append({
        "repo": repo, "path": path, "takes": takes,
        "sha": blob_sha(raw), "bytes": len(raw),
    })
    return raw.decode("utf-8")


def modern_redline():
    """The eight-model ladder, straight out of the committed table."""
    body = get("modern-redline", "loanlevel_output/table_models.csv",
               takes="the eight-model ladder, n, clusters")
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
    body = get("pe-firm-persistence", "RESULTS.md",
               takes="beta, se, 95% ci, bootstrap p, pairs")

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


def partisan_divergence():
    """The stage 0 polarization panel, as committed.

    The panel starts in 1993 but the early years are thin: 1993 carries 11
    states, 1996 carries 46. The figure therefore runs from the first year that
    carries all 50, which is 1997, and the baseline for every comparison the
    page makes is that year rather than the nominal panel start. Two years
    inside the window, 1999 and 2010, are still partial and are reported as
    such instead of being filled in.
    """
    chambers = get("partisan-divergence", "data/processed/polarization_chamber_year.csv",
                   takes="the chamber-year count")
    n_chamber_years = sum(1 for _ in csv.DictReader(io.StringIO(chambers)))
    if n_chamber_years < 1000:
        raise SystemExit(f"partisan-divergence: only {n_chamber_years} chamber-years, expected thousands")

    body = get("partisan-divergence", "data/processed/polarization_state_year.csv",
               takes="the 50 state series and the national median")
    rows = list(csv.DictReader(io.StringIO(body)))
    if not rows:
        raise SystemExit("partisan-divergence: polarization_state_year.csv parsed to zero rows")

    series = {}
    for row in rows:
        try:
            series.setdefault(row["st"], {})[int(row["year"])] = float(row["polarization"])
        except (KeyError, ValueError) as e:
            raise SystemExit(f"partisan-divergence: unexpected state-year row {row!r}: {e}")

    n_states = len(series)
    if n_states != 50:
        raise SystemExit(f"partisan-divergence: expected 50 states, got {n_states}")

    years = sorted({y for d in series.values() for y in d})
    covered = [y for y in years if sum(y in d for d in series.values()) == n_states]
    if not covered:
        raise SystemExit("partisan-divergence: no year carries all 50 states")

    base, last = covered[0], covered[-1]
    window = [y for y in years if base <= y <= last]
    partial = [y for y in window if y not in covered]

    median = {y: statistics.median([d[y] for d in series.values() if y in d]) for y in window}
    higher = sum(1 for d in series.values()
                 if base in d and last in d and d[last] > d[base])

    return {
        "n_chamber_years": n_chamber_years,
        "n_states": n_states,
        "panel_start": years[0],
        "baseline_year": base,
        "last_year": last,
        "years": window,
        "partial_years": partial,
        "states": {s: [round(d[y], 4) if y in d else None for y in window]
                   for s, d in sorted(series.items())},
        "median": [round(median[y], 4) for y in window],
        "median_change_pct": round(100 * (median[last] / median[base] - 1), 1),
        "states_higher": higher,
    }


def main():
    # Deliberately no timestamp field. The previous pipeline stamped the date
    # into its data file, so `git add` always found a diff and main collected a
    # bot commit a day whether or not a number had actually moved.
    data = {
        "modern_redline": modern_redline(),
        "pe_persistence": pe_persistence(),
        "partisan_divergence": partisan_divergence(),
        "sources": SOURCES,
    }
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")

    mr, pe = data["modern_redline"], data["pe_persistence"]
    print(f"modern-redline: raw {mr['raw_gap']:.2f}pp -> adjusted {mr['adjusted_gap']:.2f}pp "
          f"over {len(mr['models'])} models, n={mr['n']:,}")
    print(f"pe-persistence: beta {pe['beta']} [{pe['ci'][0]}, {pe['ci'][1]}], n={pe['pairs']}")
    pd_ = data["partisan_divergence"]
    print(f"partisan-divergence: {pd_['n_chamber_years']:,} chamber-years, "
          f"{pd_['n_states']} states, {pd_['baseline_year']}-{pd_['last_year']}, "
          f"median +{pd_['median_change_pct']}%, {pd_['states_higher']} states higher")
    for src in SOURCES:
        print(f"  source {src['repo']}/{src['path']} {src['sha'][:12]} ({src['bytes']:,} B)")


if __name__ == "__main__":
    main()
