"""Renders README.md through GitHub's markdown API into preview/light.html and preview/dark.html.
Images are inlined so the pages open straight from disk."""
import base64
import json
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
md = (ROOT / "README.md").read_text(encoding="utf-8")
req = urllib.request.Request(
    "https://api.github.com/markdown",
    data=json.dumps({"text": md, "mode": "markdown", "context": "ennefriday/ennefriday"}).encode(),
    headers={"Accept": "application/vnd.github+json", "Content-Type": "application/json"},
)
html = urllib.request.urlopen(req).read().decode()
(ROOT / "preview").mkdir(exist_ok=True)

for theme, bg, fg, border in [("light", "#ffffff", "#1f2328", "#d0d7de"), ("dark", "#0d1117", "#e6edf3", "#30363d")]:
    body = html
    if theme == "dark":  # use what GitHub shows a dark-mode visitor: the dark <source>, i.e. the file without -light
        body = re.sub(r'(assets/[\w-]+)-light\.svg"', lambda m: m.group(1) + ('-dark' if (ROOT / f"{m.group(1)}-dark.svg").exists() else '') + '.svg"', body)
    body = re.sub(
        r'((?:src|srcset)=)"(assets/[^"]+)"',
        lambda m: m.group(1) + '"data:image/svg+xml;base64,' + base64.b64encode((ROOT / m.group(2)).read_bytes()).decode() + '"',
        body,
    )
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Profile preview ({theme})</title>
<style>body{{background:{bg};color:{fg};font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;margin:0}}
main{{max-width:880px;margin:24px auto;padding:24px 32px;border:1px solid {border};border-radius:8px;line-height:1.5;font-size:16px}}
h2{{border-bottom:1px solid {border};padding-bottom:.3em;font-weight:600;font-size:1.5em;margin-top:24px}}
img{{max-width:100%}} a{{color:#4493f8}}</style></head><body><main>{body}</main></body></html>"""
    (ROOT / "preview" / f"{theme}.html").write_text(page, encoding="utf-8")
print("preview written")
