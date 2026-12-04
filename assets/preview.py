"""Render README.md locally and screenshot it at the real profile width.

GitHub gives a profile README a column of roughly 700px, because the avatar
sidebar takes the left of the page. A repo page gives about 900px. Figures that
look right at one width are scaled at the other, so check the narrow one: that
is where the page actually lives.

    python3 assets/preview.py            # build .preview/ and serve it
    python3 assets/preview.py --shot     # also screenshot via playwright

Needs `markdown`; --shot needs `playwright` and a chromium. Everything it
writes goes in .preview/, which is gitignored.
"""

import http.server
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".preview"
PORT = 8777

# Approximates GitHub's rendered markdown closely enough to catch layout bugs:
# inline-code pills (which break badly when a long span wraps), heading rules,
# and the light/dark swap in <picture>.
CSS = """
*{box-sizing:border-box}
html{color-scheme:light dark}
body{margin:0;padding:32px 0;background:var(--bg);color:var(--fg);
 font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;
 font-size:16px;line-height:1.5}
#col{margin:0 auto}
.markdown-body>*:first-child{margin-top:0}
h1,h2{font-weight:600;padding-bottom:.3em;margin:24px 0 16px;line-height:1.25}
h2{font-size:1.5em;border-bottom:1px solid var(--rule)}
p{margin:0 0 16px}
a{text-decoration:none;color:var(--link)}
a:hover{text-decoration:underline}
img{max-width:100%;vertical-align:middle}
pre{padding:16px;overflow:auto;font-size:85%;line-height:1.45;
 background:var(--codebg);border-radius:6px;margin:0 0 16px}
code{background:var(--inlinecode);padding:.2em .4em;border-radius:6px;font-size:85%}
pre code{background:none;padding:0;font-size:100%}
code,pre{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,monospace}
strong{font-weight:600}
:root{--bg:#fff;--fg:#1f2328;--rule:#d1d9e0b3;--link:#0969da;
 --codebg:#f6f8fa;--inlinecode:rgba(129,139,152,0.2)}
@media (prefers-color-scheme:dark){
 :root{--bg:#0d1117;--fg:#e6edf3;--rule:#3d444db3;--link:#4493f8;
  --codebg:#151b23;--inlinecode:rgba(101,108,118,0.2)}}
"""

WIDTHS = {"profile": 696, "repo": 904}


def build():
    import markdown
    body = markdown.markdown((ROOT / "README.md").read_text(encoding="utf-8"),
                             extensions=["fenced_code", "tables", "md_in_html"])
    OUT.mkdir(exist_ok=True)
    for name, width in WIDTHS.items():
        # <base href="/"> matters: without it the relative assets/ paths resolve
        # against .preview/ and every image 404s.
        (OUT / f"{name}.html").write_text(
            f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<base href="/"><title>{name}</title><style>{CSS}#col{{width:{width}px}}</style>'
            f'</head><body><div id="col"><div class="markdown-body">{body}</div></div>'
            f'</body></html>\n', encoding="utf-8")
    print(f"built {', '.join(f'{n} ({w}px)' for n, w in WIDTHS.items())} in .preview/")


def serve():
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(
        *a, directory=str(ROOT), **k)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


SHOT = """
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch({args:['--no-sandbox']});
  for (const [page_, w] of %s) {
    for (const scheme of ['light','dark']) {
      const c = await b.newContext({viewport:{width:w+64,height:1400},
        deviceScaleFactor:2, colorScheme:scheme});
      const p = await c.newPage();
      const errs = [];
      p.on('requestfailed', r => errs.push('FAILED ' + r.url()));
      await p.goto(`http://127.0.0.1:%d/.preview/${page_}.html`, {waitUntil:'networkidle'});
      await p.waitForTimeout(800);
      await p.screenshot({path:`.preview/${page_}-${scheme}.png`, fullPage:true});
      console.log(`${page_}-${scheme}.png`, errs.length ? errs.join(' | ') : 'ok');
      await c.close();
    }
  }
  await b.close();
})();
"""


def shoot():
    js = SHOT % (str([[n, w] for n, w in WIDTHS.items()]).replace("'", '"'), PORT)
    (OUT / "shot.js").write_text(js, encoding="utf-8")
    subprocess.run(["node", str(OUT / "shot.js")], cwd=ROOT, check=True)


def main():
    build()
    httpd = serve()
    if "--shot" in sys.argv:
        shoot()
        httpd.shutdown()
        return
    print(f"serving http://127.0.0.1:{PORT}/.preview/profile.html  (ctrl-c to stop)")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        httpd.shutdown()


if __name__ == "__main__":
    main()
