"""Draw the light and dark SVGs the profile README uses.

Three figures, all generated from assets/research.json, which sync_results.py
fills from the study repositories themselves. Nothing here invents data: the
coefficient ladder is the committed eight-model table from modern-redline, point
estimates and 95% intervals as estimated, and the polarization traces are the
committed stage 0 panel from partisan-divergence, one line per state.

Canvas width is 700px on purpose. A GitHub profile README renders in a column of
roughly 700px, because the avatar sidebar takes the left of the page, so a figure
drawn wider than that is scaled down and its type stops being legible.

    python3 assets/sync_results.py && python3 assets/make_assets.py
"""

import json
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
DATA = json.loads((OUT / "research.json").read_text(encoding="utf-8"))
CONTRIB = json.loads((OUT / "contributions.json").read_text(encoding="utf-8"))

W = 700

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

# Semi-transparent rules and fills so the figures sit correctly on GitHub's
# light, dark and dimmed backgrounds rather than only the two canonical ones.
THEMES = {
    "light": {
        "text": "#1f2328", "muted": "#59636e", "faint": "#818b98",
        "accent": "#0969da", "rule": "rgba(31,35,40,0.14)",
        "grid": "rgba(31,35,40,0.08)", "dim": "#8c959f",
        "chip_fill": "rgba(31,35,40,0.025)", "chip_stroke": "rgba(31,35,40,0.12)",
        "trace": "rgba(31,35,40,0.34)",
        "heat": ["rgba(31,35,40,0.06)", "#cde3fb", "#8ec2f5", "#4a9aeb", "#0969da"],
    },
    "dark": {
        "text": "#e6edf3", "muted": "#9198a1", "faint": "#6e7681",
        "accent": "#4493f8", "rule": "rgba(230,237,243,0.16)",
        "grid": "rgba(230,237,243,0.09)", "dim": "#6e7681",
        "chip_fill": "rgba(230,237,243,0.03)", "chip_stroke": "rgba(230,237,243,0.13)",
        "trace": "rgba(230,237,243,0.30)",
        "heat": ["rgba(230,237,243,0.07)", "#0d2d4f", "#15497f", "#2f7fd4", "#4493f8"],
    },
}


def svg(width, height, body):
    # The explicit encoding declaration matters: these carry ·, – and −, and are
    # fetched standalone through GitHub's image proxy.
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" fill="none" role="img">\n{body}\n</svg>\n')


def text(x, y, s, *, size, fill, family=SANS, weight=400, anchor="start", spacing=None):
    a = [f'x="{x:.1f}"', f'y="{y:.1f}"', f'font-family="{family}"',
         f'font-size="{size}"', f'fill="{fill}"']
    if weight != 400:
        a.append(f'font-weight="{weight}"')
    if anchor != "start":
        a.append(f'text-anchor="{anchor}"')
    if spacing:
        a.append(f'letter-spacing="{spacing}"')
    return f'<text {" ".join(a)}>{escape(s)}</text>'


def banner(t):
    H = 146
    o = [
        text(0, 42, "Ridhun Gujja", size=34, fill=t["text"], weight=600, spacing="-0.6"),
        text(2, 68, "econometrics · political economy · public policy",
             size=15, fill=t["muted"]),
        f'<line x1="2" y1="94" x2="300" y2="94" stroke="{t["rule"]}" stroke-width="1"/>',
        text(2, 118, "Charter School of Wilmington, class of 2029", size=12.5, fill=t["muted"], family=MONO),
        text(2, 137, "Research assistant in economics", size=12.5, fill=t["faint"], family=MONO),
    ]
    return svg(W, H, "\n".join(o))


def ladder(t):
    """Black/White mortgage denial gap as controls are added, M1 through M8.

    The story is the shape: the raw gap is cut roughly in half by observable
    characteristics and then stops moving, surviving lender and tract fixed
    effects together. First and last rows carry the accent because they are the
    two numbers the prose quotes.
    """
    mr = DATA["modern_redline"]
    models = mr["models"]

    LABEL_R, PLOT_L, PLOT_R, VALUE_R = 150, 164, 600, 700
    TOP, ROW = 44, 26
    H = TOP + ROW * len(models) + 34

    hi = max(m["hi"] for m in models)
    domain = 2 * (int(hi // 2) + 1)          # round up to an even number of points

    def px(v):
        return PLOT_L + (v / domain) * (PLOT_R - PLOT_L)

    o = [text(0, 14, "THE MODERN REDLINE", size=10.5, fill=t["faint"],
              family=MONO, spacing="1.8"),
         text(W, 14, f"denial gap, pp · n = {mr['n']:,} · {mr['clusters']} tract clusters",
              size=10.5, fill=t["faint"], family=MONO, anchor="end")]

    base = TOP + ROW * len(models)
    for g in range(0, domain + 1, 2):
        o.append(f'<line x1="{px(g):.1f}" y1="{TOP - 12}" x2="{px(g):.1f}" y2="{base - 8}" '
                 f'stroke="{t["grid"]}" stroke-width="1"/>')
        o.append(text(px(g), base + 10, str(g), size=10, fill=t["faint"],
                      family=MONO, anchor="middle"))
    o.append(text(px(domain / 2), base + 26, "percentage points", size=10,
                  fill=t["faint"], family=MONO, anchor="middle"))

    for i, m in enumerate(models):
        y = TOP + i * ROW
        lead = i == 0 or i == len(models) - 1
        color = t["accent"] if lead else t["dim"]

        o.append(text(LABEL_R, y + 4, m["label"], size=11.5,
                      fill=t["text"] if lead else t["muted"], family=MONO, anchor="end"))
        o.append(f'<line x1="{px(m["lo"]):.1f}" y1="{y:.1f}" x2="{px(m["hi"]):.1f}" y2="{y:.1f}" '
                 f'stroke="{color}" stroke-width="1.6" stroke-linecap="round" '
                 f'opacity="{0.9 if lead else 0.5}"/>')
        o.append(f'<circle cx="{px(m["gap"]):.1f}" cy="{y:.1f}" r="{3.6 if lead else 3}" '
                 f'fill="{color}"/>')
        o.append(text(VALUE_R, y + 4, f'{m["gap"]:.2f}', size=11.5,
                      fill=t["text"] if lead else t["faint"], family=MONO, anchor="end"))

    return svg(W, H, "\n".join(o))


MONTHS = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]


def _days():
    return [d for w in CONTRIB["weeks"] for d in w]


def _streaks():
    """Current and longest run of consecutive days with any contribution."""
    days = [d for d in _days() if d["count"] is not None]
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    current = 0
    for d in reversed(days):
        if d["count"] > 0:
            current += 1
        else:
            break
    return current, longest


def activity(t):
    """Contribution counters, a weekly sparkline, language bytes, the calendar.

    One figure rather than three so the README carries one <img> for the whole
    block and the pieces cannot drift apart in the layout.
    """
    weeks, days = CONTRIB["weeks"], _days()
    total, commits = CONTRIB["total"], CONTRIB["commits"]
    current, longest = _streaks()
    active = sum(1 for d in days if d["count"] > 0)
    weekly = [sum(d["count"] for d in w) for w in weeks]
    peak = max(weekly) if weekly else 0

    CARD, GAP = 448, 16
    o = []

    def card(x, y, w, h):
        return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="8" '
                f'fill="{t["chip_fill"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>')

    # ---- counters + sparkline -------------------------------------------
    H1 = 108
    o.append(card(0, 0, CARD, H1))
    o.append(text(20, 46, f"{total:,}", size=28, fill=t["text"], weight=600, family=MONO))
    o.append(text(20, 64, "contributions", size=9.5, fill=t["faint"], family=MONO, spacing="1.2"))
    o.append(text(CARD - 20, 26, f'{days[0]["date"]}  {days[-1]["date"]}',
                  size=9, fill=t["faint"], family=MONO, anchor="end"))

    sx0, sx1, sy0, sy1 = 160, CARD - 20, 36, 70
    if peak:
        pts = [(sx0 + i * (sx1 - sx0) / max(len(weekly) - 1, 1),
                sy1 - (v / peak) * (sy1 - sy0)) for i, v in enumerate(weekly)]
        o.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
                 + f' {sx1:.1f},{sy1} {sx0:.1f},{sy1}" fill="{t["accent"]}" opacity="0.14"/>')
        o.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
                 + f'" fill="none" stroke="{t["accent"]}" stroke-width="1.6" '
                 'stroke-linejoin="round" stroke-linecap="round"/>')
    o.append(f'<line x1="20" y1="82" x2="{CARD-20}" y2="82" stroke="{t["rule"]}" stroke-width="1"/>')
    # Three counters across the foot of the card. Width is measured from the
    # label rather than assumed: at a fixed 86px offset "active days" ran into
    # its own value.
    cw, cx = 9 * 0.601, 20.0
    for lab, val in (("commits", f"{commits:,}"),
                     ("public repos", f"{CONTRIB['repos']}"),
                     ("weekly peak", f"{peak}")):
        o.append(text(cx, 98, lab, size=9, fill=t["faint"], family=MONO))
        o.append(text(cx + len(lab) * cw + 8, 98, val, size=9.5, fill=t["muted"], family=MONO))
        cx += (len(lab) + len(val)) * cw + 34

    # ---- streaks ---------------------------------------------------------
    x0 = CARD + GAP
    o.append(card(x0, 0, W - x0, H1))
    for i, (lab, val, sub) in enumerate(
            (("current streak", current, "day" if current == 1 else "days"),
             ("longest streak", longest, "day" if longest == 1 else "days"))):
        y = 32 + i * 46
        o.append(text(x0 + 20, y, lab, size=9, fill=t["faint"], family=MONO, spacing="1.1"))
        o.append(text(x0 + 20, y + 24, f"{val}", size=20, fill=t["text"],
                      weight=600, family=MONO))
        o.append(text(x0 + 20 + 14 * len(str(val)) + 7, y + 24, sub,
                      size=9.5, fill=t["faint"], family=MONO))

    # ---- language bytes --------------------------------------------------
    langs = CONTRIB["languages"][:6]
    tot = sum(l["bytes"] for l in langs) or 1
    Y = H1 + 34
    o.append(text(0, Y + 8, "bytes written", size=9.5, fill=t["faint"],
                  family=MONO, spacing="1.2"))
    o.append(text(W, Y + 8, f"{tot/1024:,.0f} kb", size=9.5, fill=t["faint"],
                  family=MONO, anchor="end"))
    bar_y, bar_h, g = Y + 18, 10, 2.5
    span = W - g * (len(langs) - 1)
    x = 0.0
    for l in langs:
        w = span * l["bytes"] / tot
        o.append(f'<rect x="{x:.1f}" y="{bar_y}" width="{w:.1f}" height="{bar_h}" '
                 f'rx="{min(3, w/2):.1f}" fill="{l["color"]}"/>')
        x += w + g
    lx = 0.0
    for l in langs:
        o.append(f'<circle cx="{lx+3.5:.1f}" cy="{bar_y+30}" r="3.5" fill="{l["color"]}"/>')
        label = f'{l["name"].lower()} {100*l["bytes"]/tot:.1f}%'
        o.append(text(lx + 12, bar_y + 33.5, label, size=9.5, fill=t["muted"], family=MONO))
        lx += 12 + len(label) * 5.72 + 20

    # ---- calendar --------------------------------------------------------
    GUT, PITCH, CELL, R = 28, 12.68, 10.2, 2
    CTOP = bar_y + 76
    counts = sorted(d["count"] for d in days if d["count"] > 0)

    def level(n):
        if n <= 0 or not counts:
            return 0
        for i, q in enumerate((0.25, 0.5, 0.75)):
            if n <= counts[min(int(len(counts) * q), len(counts) - 1)]:
                return i + 1
        return 4

    seen, last_x = set(), -99.0
    for wi, week in enumerate(weeks):
        month = int(week[0]["date"][5:7])
        x = GUT + wi * PITCH
        if month not in seen and wi < len(weeks) - 2 and x - last_x >= 26:
            seen.add(month)
            last_x = x
            o.append(text(x, CTOP - 6, MONTHS[month - 1], size=9, fill=t["faint"], family=MONO))
        for day in week:
            wd = (date.fromisoformat(day["date"]).weekday() + 1) % 7
            o.append(f'<rect x="{x:.1f}" y="{CTOP + wd*PITCH:.1f}" width="{CELL}" '
                     f'height="{CELL}" rx="{R}" fill="{t["heat"][level(day["count"])]}"/>')
    for wd, lab in ((1, "mon"), (3, "wed"), (5, "fri")):
        o.append(text(0, CTOP + wd * PITCH + 8, lab, size=9, fill=t["faint"], family=MONO))

    return svg(W, int(CTOP + 7 * PITCH + 8), "\n".join(o))


def polarization(t):
    """The stage 0 panel: every state's legislative polarization, 1997 to 2022.

    Fifty thin traces and the national median over them. The point of the shape
    is that the median rises and almost every state rises with it, so the
    reader should see the bundle move rather than read a number off an axis.

    The traces draw themselves in once. SMIL survives GitHub's image proxy,
    which JavaScript does not, so the animation is stroke-dashoffset on a
    normalised pathLength rather than anything scripted. A reader who has
    animation turned off sees the finished frame, because every animate element
    freezes on its last value.
    """
    pd_ = DATA["partisan_divergence"]
    years, med = pd_["years"], pd_["median"]

    PLOT_L, PLOT_R, TOP = 34, 614, 40
    PLOT_H = 196
    base = TOP + PLOT_H
    H = base + 46

    vals = [v for row in pd_["states"].values() for v in row if v is not None]
    top = (int(max(vals) / 0.5) + 1) * 0.5

    def px(y):
        return PLOT_L + (y - years[0]) / (years[-1] - years[0]) * (PLOT_R - PLOT_L)

    def py(v):
        return base - (v / top) * PLOT_H

    def path(row):
        pts = [(px(y), py(v)) for y, v in zip(years, row) if v is not None]
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

    o = [text(0, 14, "PARTISAN DIVERGENCE", size=10.5, fill=t["faint"],
              family=MONO, spacing="1.8"),
         text(W, 14, f"state legislative polarization · {pd_['n_states']} states · "
                     f"{years[0]}-{years[-1]}",
              size=10.5, fill=t["faint"], family=MONO, anchor="end")]

    # y grid, drawn under everything
    step = 0.5 if top <= 2.5 else 1.0
    g = 0.0
    while g <= top + 1e-9:
        o.append(f'<line x1="{PLOT_L}" y1="{py(g):.1f}" x2="{PLOT_R}" y2="{py(g):.1f}" '
                 f'stroke="{t["grid"]}" stroke-width="1"/>')
        o.append(text(PLOT_L - 7, py(g) + 3.5, f"{g:.1f}", size=9.5, fill=t["faint"],
                      family=MONO, anchor="end"))
        g += step

    # the fifty states, staggered so the bundle fills in rather than flicking on
    for i, (st, row) in enumerate(pd_["states"].items()):
        o.append(
            f'<path d="{path(row)}" pathLength="1" stroke="{t["trace"]}" '
            f'stroke-width="0.9" stroke-linecap="round" '
            f'stroke-dasharray="1" stroke-dashoffset="1">'
            f'<animate attributeName="stroke-dashoffset" from="1" to="0" '
            f'begin="{0.02 * i:.2f}s" dur="1.1s" fill="freeze"/></path>'
        )

    # the median last and on top
    o.append(
        f'<path d="{path(med)}" pathLength="1" stroke="{t["accent"]}" '
        f'stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" '
        f'stroke-dasharray="1" stroke-dashoffset="1">'
        f'<animate attributeName="stroke-dashoffset" from="1" to="0" '
        f'begin="0.3s" dur="1.5s" fill="freeze"/></path>'
    )
    o.append(f'<circle cx="{px(years[-1]):.1f}" cy="{py(med[-1]):.1f}" r="3.2" '
             f'fill="{t["accent"]}" opacity="0">'
             f'<animate attributeName="opacity" from="0" to="1" begin="1.8s" '
             f'dur="0.4s" fill="freeze"/></circle>')
    o.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" '
             f'begin="1.8s" dur="0.4s" fill="freeze"/>'
             + text(PLOT_R + 10, py(med[-1]) - 3, "national", size=9.5,
                    fill=t["muted"], family=MONO)
             + text(PLOT_R + 10, py(med[-1]) + 9, "median", size=9.5,
                    fill=t["muted"], family=MONO) + '</g>')

    # x labels: the ends plus a tick every five years in between
    # Interior ticks every five years, but drop any that would sit on top of an
    # end label. 2020 and 2022 collide at this width otherwise.
    marks = [years[0], years[-1]]
    for y in years:
        if y % 5 and y in marks:
            continue
        # The last label is right-anchored and so reaches about 46px back from
        # its own tick; the first is left-anchored. Clear both accordingly.
        clear = (px(y) - px(years[0]) > 26) and (px(years[-1]) - px(y) > 54)
        if y % 5 == 0 and clear:
            marks.append(y)
    marks.sort()
    for y in marks:
        anchor = "start" if y == years[0] else "end" if y == years[-1] else "middle"
        o.append(text(px(y), base + 18, str(y), size=9.5, fill=t["faint"],
                      family=MONO, anchor=anchor))

    o.append(text(0, H - 6,
                  f"median +{pd_['median_change_pct']}% since {pd_['baseline_year']} · "
                  f"{pd_['states_higher']} of {pd_['n_states']} states higher · "
                  f"{pd_['n_chamber_years']:,} chamber-years",
                  size=10, fill=t["muted"], family=MONO))
    o.append(text(W, H - 6, "shor-mccarty · stage 0", size=10, fill=t["faint"],
                  family=MONO, anchor="end"))

    return svg(W, H, "\n".join(o))


SECTIONS = ["research", "activity", "stack", "elsewhere", "provenance"]


def section(label):
    """A lowercase monospace section rule.

    GitHub strips style and class attributes from a README, so a heading cannot
    be restyled in markup. Drawing it is the only way to get a mono lowercase
    header with a rule running off to the right.
    """
    def draw(t):
        w = len(label) * 6.6 + 16
        return svg(W, 40, "\n".join([
            text(0, 27, label, size=11, fill=t["muted"], family=MONO, spacing="1.4"),
            f'<line x1="{w:.1f}" y1="23" x2="{W}" y2="23" stroke="{t["rule"]}" stroke-width="1"/>',
        ]))
    return draw


START = "<!-- provenance:start -->"
END = "<!-- provenance:end -->"


def provenance():
    """Rewrite the provenance fold in README.md from research.json.

    Only the region between the two markers is touched, so the rest of the page
    stays hand-written. The hash on each row is the git blob SHA-1 of the bytes
    the sync actually read, which means a reader can check any number on this
    page against its source with git hash-object and nothing else.
    """
    readme = OUT.parent / "README.md"
    body = readme.read_text(encoding="utf-8")
    if START not in body or END not in body:
        raise SystemExit("README.md: provenance markers are missing")

    sources = DATA.get("sources")
    if not sources:
        raise SystemExit("research.json carries no sources; rerun sync_results.py")

    lines = []
    for src in sources:
        lines.append(f'{src["repo"]}/{src["path"]}')
        lines.append(f'  {src["sha"][:12]}  {src["bytes"]:,} B  {src["takes"]}')
    lines.append("")
    lines.append("check a row:  git hash-object <that file, in that repo>")

    wide = [l for l in lines if len(l) > 78]
    if wide:
        raise SystemExit(f"provenance row over 78 columns: {wide[0]!r}")

    block = START + "\n\n```\n" + "\n".join(lines) + "\n```\n\n" + END
    head, _, rest = body.partition(START)
    _, _, tail = rest.partition(END)
    readme.write_text(head + block + tail, encoding="utf-8")
    print(f"wrote README.md provenance block, {len(sources)} sources")


def main():
    figures = [("banner", banner), ("ladder", ladder), ("polarization", polarization),
               ("activity", activity)]
    figures += [(f"h-{lab}", section(lab)) for lab in SECTIONS]
    for name, fn in figures:
        for mode, theme in THEMES.items():
            path = OUT / f"{name}-{mode}.svg"
            path.write_text(fn(theme), encoding="utf-8")
            print(f"wrote {path.relative_to(OUT.parent)}")
    provenance()


if __name__ == "__main__":
    main()
