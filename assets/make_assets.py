"""Draw the light and dark SVGs the profile README uses.

Two figures, both generated from assets/research.json, which sync_results.py
fills from the study repositories themselves. Nothing here invents data: the
coefficient ladder is the committed eight-model table from modern-redline, point
estimates and 95% intervals as estimated.

Canvas width is 700px on purpose. A GitHub profile README renders in a column of
roughly 700px, because the avatar sidebar takes the left of the page, so a figure
drawn wider than that is scaled down and its type stops being legible.

    python3 assets/sync_results.py && python3 assets/make_assets.py
"""

import json
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
DATA = json.loads((OUT / "research.json").read_text(encoding="utf-8"))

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
    },
    "dark": {
        "text": "#e6edf3", "muted": "#9198a1", "faint": "#6e7681",
        "accent": "#4493f8", "rule": "rgba(230,237,243,0.16)",
        "grid": "rgba(230,237,243,0.09)", "dim": "#6e7681",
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
    H = 132
    o = [
        text(0, 42, "Ridhun Gujja", size=34, fill=t["text"], weight=600, spacing="-0.6"),
        text(2, 68, "econometrics · political economy · public policy",
             size=15, fill=t["muted"]),
        f'<line x1="2" y1="90" x2="300" y2="90" stroke="{t["rule"]}" stroke-width="1"/>',
        text(2, 110, "Charter School of Wilmington, class of 2029", size=12.5, fill=t["muted"], family=MONO),
        text(2, 127, "Research assistant in economics", size=12.5, fill=t["faint"], family=MONO),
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


def main():
    for name, fn in (("banner", banner), ("ladder", ladder)):
        for mode, theme in THEMES.items():
            path = OUT / f"{name}-{mode}.svg"
            path.write_text(fn(theme), encoding="utf-8")
            print(f"wrote {path.relative_to(OUT.parent)}")


if __name__ == "__main__":
    main()
