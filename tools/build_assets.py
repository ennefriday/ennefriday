"""Builds the SVG artwork for the github.com/ennefriday profile README.

    python tools/build_assets.py

Inputs:  tools/icons/devicon/*.svg, tools/icons/simple/*.svg  (official logos: Devicon MIT, Simple Icons CC0)
         tools/shots/*.png                                      (screenshots of the live sites)
Output:  assets/*.svg

GitHub serves README images through a proxy, so every SVG is self-contained: system fonts,
logos inlined, screenshots embedded as JPEG data, animation switched off for reduced motion.
"""
import base64
import io
import re
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape

from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "assets"
OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.svg"):
    old.unlink()

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Ubuntu, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'JetBrains Mono', SFMono-Regular, 'Cascadia Code', Consolas, Menlo, monospace"

# ------------------------------------------------------------------ palette: near-black + cobalt
BG = "#06070B"        # never pure black
BG2 = "#0A0C13"
CARD = "#0B0E16"
CARD2 = "#11151F"
LINE = "#1B2130"
LINE2 = "#283149"
TEXT = "#F4F7FC"
MUTED = "#9AA4BA"
FAINT = "#5F6880"
COBALT = "#2F6BFF"
AZURE = "#4C9BFF"
SKY = "#7CC4FF"
ICE = "#BFE3FF"
VIOLET = "#6E5BFF"

GUARD = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def svg(w, h, body, style="", label="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n<title>{escape(label)}</title>\n'
        f"<style>{style} {GUARD}</style>\n<defs>{SIGNATURE}{defs}</defs>\n{body}\n</svg>\n"
    )


SIGNATURE = (
    f'<linearGradient id="sig" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{COBALT}"/>'
    f'<stop offset=".55" stop-color="{AZURE}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>'
)


def save(name, content):
    (OUT / f"{name}.svg").write_text(content, encoding="utf-8")


def tw(s, size, mono=False, bold=False):
    return len(s) * size * (0.61 if mono else (0.6 if bold else 0.55))


# ------------------------------------------------------------------ official logos
SIMPLE_COLOR = {"nextdotjs": "#FFFFFF", "vercel": "#FFFFFF", "shadcnui": "#FFFFFF", "github": "#FFFFFF",
                "zod": "#408AFF", "gsap": "#0AE448", "claude": "#D97757", "gmail": "#EA4335",
                "whatsapp": "#25D366", "prettier": "#F7B93E"}
DEVICON_FILL = {"motion": "#FFF312"}  # Devicon draws this one without a fill
LOGO = {  # display name -> (source, file)
    "Next.js": ("s", "nextdotjs"), "Vercel": ("s", "vercel"), "shadcn/ui": ("s", "shadcnui"),
    "GitHub": ("s", "github"), "Zod": ("s", "zod"), "GSAP": ("s", "gsap"), "Claude Code": ("s", "claude"),
    "Gmail": ("s", "gmail"), "WhatsApp": ("s", "whatsapp"), "Prettier": ("s", "prettier"),
    "React": ("d", "react"), "TypeScript": ("d", "typescript"), "JavaScript": ("d", "javascript"),
    "HTML5": ("d", "html5"), "CSS": ("d", "css3"), "Tailwind CSS": ("d", "tailwindcss"), "Node.js": ("d", "nodejs"),
    "pnpm": ("d", "pnpm"), "Python": ("d", "python"), "Docker": ("d", "docker"),
    "GitHub Actions": ("d", "githubactions"), "PostgreSQL": ("d", "postgresql"), "Vitest": ("d", "vitest"),
    "Playwright": ("d", "playwright"), "k6": ("d", "k6"), "ESLint": ("d", "eslint"), "Git": ("d", "git"),
    "Motion": ("d", "motion"), "Cloudflare": ("d", "cloudflare"), "Cloudflare Workers": ("d", "cloudflareworkers"),
    "LinkedIn": ("d", "linkedin"),
}
_logo_cache = {}
_uid = [0]


def _load(src, name):
    if (src, name) not in _logo_cache:
        raw = (ROOT / "icons" / ("simple" if src == "s" else "devicon") / f"{name}.svg").read_text(encoding="utf-8")
        if re.search(r"<script|foreignObject|\bon\w+=|href=\"(?!#)", raw, re.I):
            raise ValueError(f"unexpected content in {name}.svg")
        vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
        inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", raw, flags=re.S)
        inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S)
        if src == "s":
            inner = f'<g fill="{SIMPLE_COLOR[name]}">{inner}</g>'
        elif name in DEVICON_FILL:
            inner = f'<g fill="{DEVICON_FILL[name]}">{inner}</g>'
        _logo_cache[(src, name)] = (vb, inner)
    return _logo_cache[(src, name)]


def logo(display, x, y, size):
    """Official logo placed in a size x size box. Unknown names draw a neutral glyph."""
    if display not in LOGO:
        return glyph(display, x, y, size)
    vb, inner = _load(*LOGO[display])
    _uid[0] += 1
    p = f"L{_uid[0]}_"
    inner = re.sub(r'id="([^"]+)"', rf'id="{p}\1"', inner)
    inner = re.sub(r"url\(#([^)]+)\)", rf"url(#{p}\1)", inner)
    inner = re.sub(r'href="#([^"]+)"', rf'href="#{p}\1"', inner)
    return f'<svg x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" viewBox="{vb}">{inner}</svg>'


def glyph(kind, x, y, s):
    k = s / 24
    if kind in ("Recharts",):
        return (f'<g transform="translate({x},{y}) scale({k})" fill="none" stroke="{SKY}" stroke-width="2" stroke-linecap="round">'
                '<path d="M3 20h18"/><path d="M5 16l5-6 4 4 6-8"/><circle cx="20" cy="6" r="1.6" fill="#7CC4FF"/></g>')
    if kind in ("IndexedDB", "Database"):
        return (f'<g transform="translate({x},{y}) scale({k})" fill="none" stroke="{SKY}" stroke-width="2">'
                '<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 1.7 3.6 3 8 3s8-1.3 8-3v-13"/>'
                '<path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></g>')
    return (f'<g transform="translate({x},{y}) scale({k})" fill="none" stroke="{SKY}" stroke-width="2">'
            '<rect x="3" y="3" width="18" height="18" rx="5"/></g>')


# ------------------------------------------------------------------ screenshots
def shot(name, w, h, box=None):
    """Crop a screenshot to w:h from the top (or to box), shrink to 2x display size, return a JPEG data URI."""
    im = Image.open(ROOT / "shots" / f"{name}.png").convert("RGB")
    if box:
        im = im.crop(box)
    W = im.width
    H = int(W * h / w)
    im = im.crop((0, 0, W, min(H, im.height))).resize((w * 2, h * 2), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=70, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def browser_bar(x, y, w, url, h=30):
    return (
        f'<circle cx="{x + 16}" cy="{y + h / 2}" r="4.5" fill="#FF5F57"/><circle cx="{x + 30}" cy="{y + h / 2}" r="4.5" fill="#FEBC2E"/>'
        f'<circle cx="{x + 44}" cy="{y + h / 2}" r="4.5" fill="#28C840"/>'
        f'<rect x="{x + 60}" y="{y + 6}" width="{min(w - 130, tw(url, 10.5, True) + 30):.0f}" height="{h - 12}" rx="{(h - 12) / 2}" fill="{BG}" stroke="{LINE2}"/>'
        f'<path d="M{x + 70} {y + h / 2 - 2.5} v-1 a2.5 2.5 0 0 1 5 0 v1" fill="none" stroke="{FAINT}" stroke-width="1.2"/>'
        f'<rect x="{x + 69}" y="{y + h / 2 - 2.5}" width="7" height="5.5" rx="1" fill="{FAINT}"/>'
        f'<text x="{x + 82}" y="{y + h / 2 + 3.6}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{escape(url)}</text>'
    )


def logo_chip(x, y, name, label=None, size=13, h=28):
    label = label or name
    w = len(label) * 12.5 * 0.56 + 42
    return (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{h / 2}" fill="{CARD2}" stroke="{LINE2}"/>'
        + logo(name, x + 11, y + (h - 16) / 2, 16)
        + f'<text x="{x + 33}" y="{y + h / 2 + 4.3}" font-family="{SANS}" font-size="12.5" fill="{TEXT}">{escape(label)}</text>'
    ), w


# ------------------------------------------------------------------ header
def header():
    w, h = 900, 370
    wx, wy, ww, wh = 540, 58, 318, 222
    blocks = [(wx + 22, wy + 58, 130, 16, 6), (wx + 22, wy + 84, 170, 8, 4), (wx + 22, wy + 99, 140, 8, 4),
              (wx + 22, wy + 120, 78, 24, 12), (wx + 210, wy + 54, 86, 92, 12),
              (wx + 22, wy + 164, 84, 40, 8), (wx + 117, wy + 164, 84, 40, 8), (wx + 212, wy + 164, 84, 40, 8)]
    draw = "".join(
        f'<rect class="draw" style="--l:{2 * (bw + bh)};animation-delay:{.4 + i * .2:.2f}s" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="{r}" '
        f'fill="{COBALT}" fill-opacity=".07" stroke="url(#sig)" stroke-width="1.6" stroke-dasharray="{2 * (bw + bh)}"/>'
        for i, (x, y, bw, bh, r) in enumerate(blocks))
    floats = [("Next.js", wx - 30, wy + 20, 0), ("Cloudflare", wx + ww - 22, wy - 26, .8),
              ("TypeScript", wx - 22, wy + wh - 40, 1.6), ("React", wx + ww - 26, wy + wh - 18, 2.4)]
    float_svg = "".join(
        f'<g class="float" style="animation-delay:{d}s"><rect x="{x}" y="{y}" width="50" height="50" rx="14" fill="{CARD2}" stroke="{LINE2}"/>'
        f'<rect x="{x}" y="{y}" width="50" height="50" rx="14" fill="url(#chipglow)"/>{logo(n, x + 12, y + 12, 26)}</g>'
        for n, x, y, d in floats)
    stats = [("5", "LIVE SITES"), ("1", "EXAM-PREP PLATFORM"), ("Next.js + Cloudflare", "MAIN STACK")]
    sx, stat_svg = 52, ""
    for i, (v, l) in enumerate(stats):
        stat_svg += (f'<text class="rise" style="animation-delay:{.7 + i * .12:.2f}s" x="{sx}" y="300" font-family="{SANS}" font-size="{24 if len(v) < 4 else 17}" font-weight="800" fill="{TEXT}">{escape(v)}</text>'
                     f'<text class="rise" style="animation-delay:{.75 + i * .12:.2f}s" x="{sx}" y="322" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="{FAINT}">{l}</text>')
        step = max(tw(v, 24 if len(v) < 4 else 17, bold=True), tw(l, 10.5, True) + 16) + 34
        if i < 2:
            stat_svg += f'<path d="M{sx + step - 17} 282 V326" stroke="{LINE2}"/>'
        sx += step
    defs = f"""
<radialGradient id="a1" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{COBALT}" stop-opacity=".75"/><stop offset="1" stop-color="{COBALT}" stop-opacity="0"/></radialGradient>
<radialGradient id="a2" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".5"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<radialGradient id="a3" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{SKY}" stop-opacity=".35"/><stop offset="1" stop-color="{SKY}" stop-opacity="0"/></radialGradient>
<radialGradient id="chipglow" cx=".5" cy="0" r="1"><stop offset="0" stop-color="{AZURE}" stop-opacity=".18"/><stop offset="1" stop-color="{AZURE}" stop-opacity="0"/></radialGradient>
<radialGradient id="fade" cx=".75" cy=".4" r=".75"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="dotmask"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#C9DAFF" fill-opacity=".16"/></pattern>
<linearGradient id="name" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="{ICE}"/></linearGradient>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{COBALT}"/><stop offset=".5" stop-color="{SKY}"/><stop offset="1" stop-color="{AZURE}"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="6s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CARD2}" stop-opacity=".92"/><stop offset="1" stop-color="{CARD}" stop-opacity=".82"/></linearGradient>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="20"/></clipPath>"""
    style = (
        ".draw { animation: draw 1.5s ease-out both } @keyframes draw { from { stroke-dashoffset: var(--l); fill-opacity:0 } to { stroke-dashoffset:0 } }"
        ".float { animation: float 6s ease-in-out infinite } @keyframes float { 0%,100% { transform: translateY(0) } 50% { transform: translateY(-7px) } }"
        ".rise { animation: rise .9s cubic-bezier(.2,.7,.2,1) both } @keyframes rise { from { opacity:0; transform: translateY(10px) } to { opacity:1; transform:none } }"
        ".drift { animation: drift 14s ease-in-out infinite alternate } @keyframes drift { to { transform: translate(-40px, 18px) } }"
        ".beat { animation: beat 2s ease-in-out infinite } @keyframes beat { 50% { opacity:.3 } }"
        ".caret { animation: blink 1.1s steps(1) infinite } @keyframes blink { 50% { opacity:0 } }"
    )
    body = f"""
<g clip-path="url(#frame)">
  <rect width="{w}" height="{h}" fill="{BG}"/>
  <g class="drift"><ellipse cx="720" cy="110" rx="330" ry="190" fill="url(#a1)"/><ellipse cx="860" cy="330" rx="260" ry="160" fill="url(#a2)"/></g>
  <ellipse cx="160" cy="-20" rx="300" ry="120" fill="url(#a3)"/>
  <rect width="{w}" height="{h}" fill="url(#dots)" mask="url(#dotmask)"/>
  <rect x="0" y="{h - 3}" width="{w}" height="3" fill="url(#sig)"/>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="{LINE}"/>
<g class="rise"><rect x="50" y="52" width="208" height="28" rx="14" fill="{CARD2}" fill-opacity=".8" stroke="{LINE2}"/>
  <circle class="beat" cx="66" cy="66" r="4" fill="{AZURE}"/>
  <text x="78" y="70.5" font-family="{MONO}" font-size="12" fill="{MUTED}">github.com/<tspan fill="{TEXT}">ennefriday</tspan></text></g>
<text class="rise" style="animation-delay:.12s" x="48" y="152" font-family="{SANS}" font-size="62" font-weight="800" letter-spacing="-2" textLength="452" lengthAdjust="spacingAndGlyphs" fill="url(#name)">Emmanuel Enne</text>
<text class="rise" style="animation-delay:.24s" x="51" y="194" font-family="{SANS}" font-size="26" font-weight="700" letter-spacing="-.4" fill="url(#shine)">Full-stack developer</text>
<text class="rise" style="animation-delay:.36s" x="52" y="230" font-family="{SANS}" font-size="16.5" fill="{MUTED}">I build complete websites and apps, from the</text>
<text class="rise" style="animation-delay:.42s" x="52" y="252" font-family="{SANS}" font-size="16.5" fill="{MUTED}">first sketch to the live link.<tspan class="caret" fill="{AZURE}" font-family="{MONO}"> ▍</tspan></text>
{stat_svg}
<g>
  <rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="16" fill="url(#glass)" stroke="{LINE2}"/>
  <path d="M{wx} {wy + 34} H{wx + ww}" stroke="{LINE2}"/>
  {browser_bar(wx, wy + 2, ww, "your-next-site.vercel.app", 30)}
  {draw}
</g>
{float_svg}
"""
    return svg(w, h, body, style, "Emmanuel Enne, full-stack developer. I build complete websites and apps, from the first sketch to the live link. 5 live sites, 1 exam-prep platform, main stack Next.js and Cloudflare.", defs)


# ------------------------------------------------------------------ about terminal
ABOUT = [
    ("name", "Emmanuel Enne"),
    ("role", "Full-stack developer"),
    ("builds", "Websites, web apps and the backends behind them"),
    ("frontend", "Next.js, React, TypeScript, Tailwind CSS, Motion"),
    ("backend", "Cloudflare Workers, D1, R2, KV, Postgres"),
    ("testing", "Vitest, Playwright, k6"),
    ("shipped", "5 live sites and a Claude Code skill"),
    ("reach", "Email, LinkedIn or WhatsApp, at the end of this page"),
]


def about():
    w, top, lh = 900, 46, 29
    y0 = top + 42
    prompt = (f'<tspan fill="{AZURE}">emmanuel</tspan><tspan fill="{FAINT}">@</tspan><tspan fill="{SKY}">dev</tspan>'
              f'<tspan fill="{FAINT}"> ~ </tspan><tspan fill="{COBALT}">❯ </tspan>')
    rows = [f'<text class="ln" x="32" y="{y0}">{prompt}<tspan fill="{TEXT}">cat about.txt</tspan></text>']
    for i, (k, v) in enumerate(ABOUT):
        y = y0 + (i + 1) * lh + 6
        rows.append(f'<g class="ln" style="animation-delay:{.35 + i * .22:.2f}s"><text x="52" y="{y}" fill="{SKY}">{escape(k)}</text>'
                    f'<text x="168" y="{y}" fill="{TEXT}">{escape(v)}</text></g>')
    yl = y0 + (len(ABOUT) + 1) * lh + 18
    rows.append(f'<text class="ln" style="animation-delay:{.35 + len(ABOUT) * .22:.2f}s" x="32" y="{yl}">{prompt}<tspan class="caret" fill="{AZURE}">▍</tspan></text>')
    h = yl + 30
    style = (".ln { animation: type .45s ease-out both } @keyframes type { from { opacity:0; transform: translateX(-6px) } to { opacity:1; transform:none } }"
             ".caret { animation: blink 1.1s steps(1) infinite } @keyframes blink { 50% { opacity:0 } }")
    defs = (f'<clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/></clipPath>'
            f'<radialGradient id="g" cx="1" cy="0" r="1"><stop offset="0" stop-color="{COBALT}" stop-opacity=".18"/><stop offset="1" stop-color="{COBALT}" stop-opacity="0"/></radialGradient>')
    body = f"""
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{CARD}"/><rect width="{w}" height="{h}" fill="url(#g)"/>
<rect width="{w}" height="{top}" fill="{CARD2}"/><path d="M0 {top} H{w}" stroke="{LINE}"/>
<rect x="0" y="0" width="{w}" height="2" fill="url(#sig)"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{LINE}"/>
<circle cx="26" cy="{top / 2}" r="6" fill="#FF5F57"/><circle cx="46" cy="{top / 2}" r="6" fill="#FEBC2E"/><circle cx="66" cy="{top / 2}" r="6" fill="#28C840"/>
<text x="{w / 2}" y="{top / 2 + 4.5}" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{MUTED}">about.txt · zsh</text>
<g font-family="{MONO}" font-size="15.5">{''.join(rows)}</g>
"""
    return svg(w, h, body, style, "About me. " + ". ".join(f"{k}: {v}" for k, v in ABOUT), defs)


# ------------------------------------------------------------------ flagship: All Inclusive Tutorial
def flagship():
    w, h = 900, 700
    img = shot("aitweb", 384, 216, box=(40, 0, 1400, 765))  # stops above the cookie banner
    sx, sy, sw, sh = 486, 40, 384, 216
    title_rows = wrap("An exam-prep platform for JAMB, WAEC, NECO and Post-UTME students: online classes, subject notes, CBT practice and progress tracking.", 46)
    desc = "".join(f'<text x="36" y="{150 + i * 22}" font-family="{SANS}" font-size="14.5" fill="{MUTED}">{escape(r)}</text>' for i, r in enumerate(title_rows))

    def col(x, y, cw, ch, label, accent):
        return (f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="16" fill="{CARD2}" stroke="{LINE2}"/>'
                f'<rect x="{x + 18}" y="{y}" width="60" height="2" fill="{accent}"/>'
                f'<text x="{x + 18}" y="{y + 28}" font-family="{MONO}" font-size="10.5" letter-spacing="1.6" fill="{FAINT}">{label}</text>')

    def row(x, y, name, title, note, size=20):
        return (f'<rect x="{x}" y="{y}" width="34" height="34" rx="9" fill="{BG2}" stroke="{LINE}"/>'
                + logo(name, x + 7, y + 7, size)
                + f'<text x="{x + 46}" y="{y + 15}" font-family="{SANS}" font-size="13.5" font-weight="700" fill="{TEXT}">{escape(title)}</text>'
                + f'<text x="{x + 46}" y="{y + 31}" font-family="{SANS}" font-size="11.5" fill="{MUTED}">{escape(note)}</text>')

    dy = 330
    ax, bx, cx_ = 30, 322, 614
    cw, ch = 256, 268
    # Column A: in the browser
    a_items = [("Next.js", "Next.js"), ("React", "React"), ("TypeScript", "TypeScript"), ("Tailwind CSS", "Tailwind CSS"),
               ("shadcn/ui", "shadcn/ui"), ("Motion", "Motion"), ("Recharts", "Recharts"), ("IndexedDB", "IndexedDB")]
    a_svg = col(ax, dy, cw, ch, "IN THE BROWSER", COBALT)
    for i, (n, t) in enumerate(a_items):
        x = ax + 18 + (i % 2) * 120
        y = dy + 46 + (i // 2) * 54
        a_svg += (f'<rect x="{x}" y="{y}" width="34" height="34" rx="9" fill="{BG2}" stroke="{LINE}"/>' + logo(n, x + 7, y + 7, 20)
                  + f'<text x="{x + 42}" y="{y + 22}" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{TEXT}">{escape(t)}</text>')
    # Column B: at the edge
    b_svg = col(bx, dy, cw, ch, "AT THE EDGE", AZURE)
    b_svg += (f'<rect x="{bx + 18}" y="{dy + 44}" width="{cw - 36}" height="74" rx="12" fill="{BG2}" stroke="{AZURE}" stroke-opacity=".45"/>'
              f'<rect x="{bx + 18}" y="{dy + 44}" width="{cw - 36}" height="74" rx="12" fill="url(#edgeglow)"/>'
              + logo("Cloudflare Workers", bx + 32, dy + 60, 42)
              + f'<text x="{bx + 86}" y="{dy + 78}" font-family="{SANS}" font-size="14" font-weight="800" fill="{TEXT}">Cloudflare Workers</text>'
              f'<text x="{bx + 86}" y="{dy + 97}" font-family="{SANS}" font-size="11.5" fill="{MUTED}">Next.js served via OpenNext</text>')
    b_svg += row(bx + 18, dy + 136, "Cloudflare", "Turnstile", "Bot check on sign-up and login")
    b_svg += row(bx + 18, dy + 180, "Cloudflare", "Durable Objects", "Rate limits, revalidation queue")
    b_svg += row(bx + 18, dy + 224, "Zod", "Zod", "Every input validated")
    # Column C: data & jobs
    c_svg = col(cx_, dy, cw, ch, "DATA AND JOBS", SKY)
    for i, (n, t, note) in enumerate([("Cloudflare", "D1", "CBT question bank"), ("Cloudflare", "R2", "File storage and page cache"),
                                      ("Cloudflare", "KV", "Feature flags"), ("Cloudflare", "Queues", "Background jobs"),
                                      ("PostgreSQL", "Postgres + PostgREST", "Core data, tested with pgTAP")]):
        c_svg += row(cx_ + 18, dy + 44 + i * 44, n, t, note)
    # connectors
    links = ""
    for x1, x2 in ((ax + cw, bx), (bx + cw, cx_)):
        ym = dy + ch / 2
        links += (f'<path d="M{x1} {ym} H{x2}" stroke="{LINE2}" stroke-width="2"/>'
                  f'<path class="flow" d="M{x1} {ym} H{x2}" stroke="url(#sig)" stroke-width="2" stroke-dasharray="6 8"/>'
                  f'<circle cx="{x1}" cy="{ym}" r="3.5" fill="{AZURE}"/><path d="M{x2 - 7} {ym - 4.5} L{x2} {ym} L{x2 - 7} {ym + 4.5}" fill="none" stroke="{SKY}" stroke-width="2"/>')
    # quality strip
    qy = dy + ch + 26
    q = f'<text x="36" y="{qy + 4}" font-family="{MONO}" font-size="10.5" letter-spacing="1.6" fill="{FAINT}">TESTED AND SHIPPED WITH</text>'
    qy += 18
    qx = 30
    for n in ["Vitest", "Playwright", "k6", "ESLint", "Prettier", "GitHub Actions", "Docker", "pnpm"]:
        el, cwid = logo_chip(qx, qy, n)
        if qx + cwid > w - 20:
            break
        q += el
        qx += cwid + 7
    defs = f"""
<clipPath id="shotclip"><rect x="{sx}" y="{sy + 30}" width="{sw}" height="{sh}" rx="0"/></clipPath>
<clipPath id="card"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20"/></clipPath>
<radialGradient id="halo" cx=".8" cy=".1" r=".7"><stop offset="0" stop-color="{COBALT}" stop-opacity=".26"/><stop offset="1" stop-color="{COBALT}" stop-opacity="0"/></radialGradient>
<radialGradient id="edgeglow" cx=".5" cy="0" r="1"><stop offset="0" stop-color="{AZURE}" stop-opacity=".2"/><stop offset="1" stop-color="{AZURE}" stop-opacity="0"/></radialGradient>
<linearGradient id="shotfade" x1="0" y1="0" x2="0" y2="1"><stop offset=".6" stop-color="{CARD}" stop-opacity="0"/><stop offset="1" stop-color="{CARD}" stop-opacity=".85"/></linearGradient>"""
    style = (".flow { animation: flow 1.2s linear infinite } @keyframes flow { to { stroke-dashoffset: -28 } }"
             ".beat { animation: beat 2s ease-in-out infinite } @keyframes beat { 50% { opacity:.3 } }")
    body = f"""
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{CARD}"/><rect width="{w}" height="{h}" fill="url(#halo)"/>
<rect width="{w}" height="3" fill="url(#sig)"/><path d="M0 {dy - 46} H{w}" stroke="{LINE}" stroke-dasharray="2 6"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="{LINE2}"/>
<rect x="36" y="38" width="150" height="26" rx="13" fill="{COBALT}" fill-opacity=".14" stroke="{COBALT}" stroke-opacity=".6"/>
<circle class="beat" cx="52" cy="51" r="4" fill="{SKY}"/>
<text x="63" y="55.5" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{ICE}">FLAGSHIP BUILD</text>
<rect x="196" y="38" width="146" height="26" rx="13" fill="{CARD2}" stroke="{LINE2}"/>
<text x="269" y="55.5" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.4" fill="{TEXT}">LEAD DEVELOPER</text>
<text x="34" y="116" font-family="{SANS}" font-size="36" font-weight="800" letter-spacing="-1.2" fill="{TEXT}">All Inclusive Tutorial</text>
{desc}
<rect x="36" y="{150 + len(title_rows) * 22 + 6}" width="276" height="32" rx="16" fill="url(#sig)"/>
<text x="174" y="{150 + len(title_rows) * 22 + 27}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="#FFFFFF">Visit allinclusivetutorials.com ↗</text>
<g transform="translate(37 {150 + len(title_rows) * 22 + 41})" fill="none" stroke="{FAINT}" stroke-width="1.3"><rect x="0" y="4.5" width="9" height="7" rx="1.5" fill="{FAINT}" stroke="none"/><path d="M2 4.5 V3 a2.5 2.5 0 0 1 5 0 V4.5"/></g>
<text x="53" y="{150 + len(title_rows) * 22 + 52}" font-family="{MONO}" font-size="11" fill="{FAINT}">allinclusiveonlinetutorials/ait-web-app · private repo</text>
<g><rect x="{sx}" y="{sy}" width="{sw}" height="{sh + 30}" rx="12" fill="{CARD2}" stroke="{LINE2}"/>
{browser_bar(sx, sy, sw, "allinclusivetutorials.com")}
<image clip-path="url(#shotclip)" x="{sx}" y="{sy + 30}" width="{sw}" height="{sh}" preserveAspectRatio="xMidYMin slice" href="{img}"/>
<rect x="{sx}" y="{sy + 30}" width="{sw}" height="{sh}" fill="url(#shotfade)"/>
<rect x="{sx}" y="{sy}" width="{sw}" height="{sh + 30}" rx="12" fill="none" stroke="{LINE2}"/></g>
<text x="36" y="{dy - 16}" font-family="{MONO}" font-size="11" letter-spacing="1.6" fill="{SKY}">HOW IT'S BUILT</text>
{links}{a_svg}{b_svg}{c_svg}{q}
"""
    label = ("All Inclusive Tutorial, my flagship build, where I'm the lead developer: an exam-prep platform for JAMB, WAEC, NECO and Post-UTME students "
             "at allinclusivetutorials.com, with online classes, subject notes, CBT practice and progress tracking. The code is in the private repo allinclusiveonlinetutorials/ait-web-app. "
             "Browser: Next.js, React, TypeScript, Tailwind CSS, shadcn/ui, Motion, Recharts, IndexedDB. Edge: Cloudflare Workers via OpenNext, "
             "Turnstile, Durable Objects, Zod. Data: Cloudflare D1, R2, KV, Queues, Postgres with PostgREST and pgTAP. "
             "Tested and shipped with Vitest, Playwright, k6, ESLint, Prettier, GitHub Actions, Docker and pnpm.")
    return svg(w, h, body, style, label, defs)


# ------------------------------------------------------------------ project cards
PROJECTS = [
    dict(slug="rivo-vogue", shot="rivo-vogue", name="Rivo Vogue", url="rivo-vogue.vercel.app", kind="LIVE",
         tag="BRIDAL · TAILORING · UGHELLI", desc="Bridal gown rentals, bespoke tailoring and a fashion academy in Ughelli, Delta State.",
         stack=["Next.js", "Tailwind CSS", "Motion", "GSAP"]),
    dict(slug="novaspark", shot="novaspark", name="Nova Spark Tutorial", url="novasparktutorial.vercel.app", kind="LIVE",
         tag="EDUCATION · STEM", desc="Live maths, physics and chemistry classes for JAMB, WAEC, NECO and GCE candidates.",
         stack=["HTML5", "CSS", "JavaScript"]),
    dict(slug="naijathreads", shot="naijathreads", name="NaijaThreads", url="naijathread.vercel.app", kind="LIVE",
         tag="E-COMMERCE · FASHION", desc="A marketplace that connects shoppers with Nigerian designers and tailors.",
         stack=["HTML5", "CSS", "JavaScript"]),
    dict(slug="atlas-roast", shot="atlas-roast", name="Atlas Roast Co.", url="atlasroast.vercel.app", kind="LIVE",
         tag="BRAND · COFFEE", desc="A website for a coffee roastery, with its story, sourcing and products.",
         stack=["HTML5", "CSS", "JavaScript"]),
    dict(slug="comeagain", shot="comeagain", name="Come Again", url="github.com/ennefriday/comeagain", kind="CODE",
         tag="RESTAURANT · HOSPITALITY", desc="A site for a Nigerian restaurant: menu, story, reservations and contact pages.",
         stack=["HTML5", "CSS"]),
    dict(slug="visual-generator", shot=None, name="Website Visual Generator", url="github.com/ennefriday/website-visual-generator", kind="CODE",
         tag="AI TOOLING · PYTHON", desc="A Claude Code skill and Python toolkit that makes images and real SVG art for websites.",
         stack=["Python", "Cloudflare", "Claude Code"]),
]


def wvg_art(x, y, w, h):
    """Stand-in preview for the one project without a website: a run of the tool."""
    tiles = ""
    cols = [(COBALT, SKY), (VIOLET, AZURE), ("#0EA5E9", "#22D3EE"), (AZURE, ICE)]
    for i in range(4):
        tx = x + 236 + (i % 2) * 92
        ty = y + 24 + (i // 2) * 84
        a, b = cols[i]
        tiles += (f'<linearGradient id="t{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}" stop-opacity=".4"/></linearGradient>'
                  f'<rect x="{tx}" y="{ty}" width="82" height="74" rx="10" fill="url(#t{i})" fill-opacity=".85"/>')
    tiles += (f'<circle cx="{x + 277}" cy="{y + 58}" r="16" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="2"/>'
              f'<path d="M{x + 336} {y + 172} l18 -30 l18 30 z" fill="#fff" fill-opacity=".6"/>')
    lines = [("❯ ", "wvg generate hero"), ("", "  model   flux-2-klein"), ("", "  size    1600×900"), ("", "  → hero.webp  142 KB"),
             ("❯ ", "wvg svg --icon spark"), ("", "  → spark.svg  valid")]
    term = "".join(f'<text x="{x + 20}" y="{y + 40 + i * 24}" font-family="{MONO}" font-size="11.5"><tspan fill="{AZURE}">{p}</tspan>'
                   f'<tspan fill="{TEXT if p else MUTED}">{escape(t)}</tspan></text>' for i, (p, t) in enumerate(lines))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{BG2}"/>{tiles}{term}'


def card(p):
    w, h = 440, 380
    ix, iy, iw, ih = 0, 34, w, 190
    preview = (f'<image x="{ix}" y="{iy}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMin slice" href="{shot(p["shot"], iw, ih)}"/>'
               if p["shot"] else wvg_art(ix, iy, iw, ih))
    lines = wrap(p["desc"], 52)
    desc = "".join(f'<text x="22" y="{iy + ih + 70 + i * 19}" font-family="{SANS}" font-size="13.5" fill="{MUTED}">{escape(l)}</text>' for i, l in enumerate(lines[:2]))
    chips, x = "", 22
    for s in p["stack"]:
        el, cw = logo_chip(x, h - 46, s, size=12, h=26)
        chips += el
        x += cw + 7
    url = p["url"].replace("github.com/ennefriday/", "github.com/…/")
    defs = (f'<clipPath id="cc"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/></clipPath>'
            f'<linearGradient id="fadeimg" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="{CARD}" stop-opacity="0"/><stop offset="1" stop-color="{CARD}"/></linearGradient>')
    style = ".beat { animation: beat 2s ease-in-out infinite } @keyframes beat { 50% { opacity:.3 } }"
    badge_col = "#28C840" if p["kind"] == "LIVE" else SKY
    body = f"""
<g clip-path="url(#cc)">
  <rect width="{w}" height="{h}" fill="{CARD}"/>
  {preview}
  {'<rect x="%s" y="%s" width="%s" height="%s" fill="url(#fadeimg)"/>' % (ix, iy, iw, ih) if p["shot"] else ""}
  <rect width="{w}" height="34" fill="{CARD2}"/><path d="M0 34 H{w}" stroke="{LINE}"/>
  <rect x="0" y="0" width="{w}" height="2" fill="url(#sig)"/>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{LINE2}"/>
{browser_bar(0, 2, w, url, 30)}
<rect x="{w - 64}" y="9" width="50" height="18" rx="9" fill="{badge_col}" fill-opacity=".14" stroke="{badge_col}" stroke-opacity=".55"/>
<circle class="beat" cx="{w - 53}" cy="18" r="3" fill="{badge_col}"/>
<text x="{w - 45}" y="21.6" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{badge_col}">{p['kind']}</text>
<text x="22" y="{iy + ih + 18}" font-family="{MONO}" font-size="10.5" letter-spacing="1.4" fill="{SKY}">{escape(p['tag'])}</text>
<text x="21" y="{iy + ih + 46}" font-family="{SANS}" font-size="23" font-weight="800" letter-spacing="-.5" fill="{TEXT}">{escape(p['name'])}<tspan dx="8" font-size="17" fill="{AZURE}">↗</tspan></text>
{desc}
{chips}
"""
    return svg(w, h, body, style, f"{p['name']}: {p['desc']} Built with {', '.join(p['stack'])}.", defs)


# ------------------------------------------------------------------ stack
STACK = [
    ("LANGUAGES", ["TypeScript", "JavaScript", "Python", "HTML5", "CSS"]),
    ("FRONTEND", ["Next.js", "React", "Tailwind CSS", "shadcn/ui", "Motion", "GSAP", "Zod"]),
    ("BACKEND & CLOUD", ["Node.js", "Cloudflare Workers", "Cloudflare", "PostgreSQL", "Docker"]),
    ("TESTING & QUALITY", ["Vitest", "Playwright", "k6", "ESLint", "Prettier"]),
    ("TOOLS & DELIVERY", ["Git", "GitHub", "GitHub Actions", "pnpm", "Vercel", "Claude Code"]),
]
SHORT = {"Cloudflare Workers": "Workers", "Cloudflare": "D1 · R2 · KV", "GitHub Actions": "Actions", "Tailwind CSS": "Tailwind",
         "PostgreSQL": "Postgres", "Claude Code": "Claude Code"}


def stack():
    w, tile, gap, x0 = 900, 74, 22, 190
    rows, y, n = "", 28, 0
    for label, items in STACK:
        rows += f'<text x="32" y="{y + 36}" font-family="{MONO}" font-size="10.5" letter-spacing="1.6" fill="{FAINT}">{escape(label)}</text>'
        for i, name in enumerate(items):
            x = x0 + i * (tile + gap)
            n += 1
            rows += (f'<g class="pop" style="animation-delay:{n * .04:.2f}s">'
                     f'<rect x="{x + 11}" y="{y}" width="52" height="52" rx="14" fill="{CARD2}" stroke="{LINE2}"/>'
                     f'<rect x="{x + 11}" y="{y}" width="52" height="52" rx="14" fill="url(#tileglow)"/>'
                     + logo(name, x + 22, y + 11, 30)
                     + f'<text x="{x + 37}" y="{y + 70}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{MUTED}">{escape(SHORT.get(name, name))}</text></g>')
        y += 92
        if label != STACK[-1][0]:
            rows += f'<path d="M32 {y - 10} H{w - 32}" stroke="{LINE}" stroke-dasharray="2 6"/>'
    h = y + 4
    defs = (f'<radialGradient id="tileglow" cx=".5" cy="0" r="1"><stop offset="0" stop-color="{AZURE}" stop-opacity=".16"/><stop offset="1" stop-color="{AZURE}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="sc"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/></clipPath>'
            f'<radialGradient id="sh" cx="0" cy="0" r="1"><stop offset="0" stop-color="{COBALT}" stop-opacity=".14"/><stop offset="1" stop-color="{COBALT}" stop-opacity="0"/></radialGradient>')
    style = ".pop { animation: pop .5s cubic-bezier(.2,.7,.2,1) both } @keyframes pop { from { opacity:0; transform: translateY(6px) } to { opacity:1; transform:none } }"
    body = f"""
<g clip-path="url(#sc)"><rect width="{w}" height="{h}" fill="{CARD}"/><rect width="{w}" height="{h}" fill="url(#sh)"/><rect width="{w}" height="2" fill="url(#sig)"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{LINE}"/>
{rows}
"""
    label = "Tech I work with. " + ". ".join(f"{l.title()}: {', '.join(i)}" for l, i in STACK)
    return svg(w, h, body, style, label, defs)


# ------------------------------------------------------------------ contact buttons
CONTACTS = [("email", "Gmail", "Email", "ennefriday@gmail.com"),
            ("linkedin", "LinkedIn", "LinkedIn", "in/emmanuel-enne"),
            ("whatsapp", "WhatsApp", "WhatsApp", "+234 708 883 5025")]


def contact(icon_name, title, sub):
    w, h = 290, 80
    defs = (f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{COBALT}" stop-opacity=".2"/><stop offset="1" stop-color="{COBALT}" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="k"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/></clipPath>')
    body = f"""
<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{CARD}"/><rect width="{w}" height="{h}" fill="url(#g)"/><rect width="{w}" height="2" fill="url(#sig)"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{LINE2}"/>
<rect x="18" y="16" width="48" height="48" rx="14" fill="{CARD2}" stroke="{LINE2}"/>
{logo(icon_name, 29, 27, 26)}
<text x="82" y="36" font-family="{SANS}" font-size="17" font-weight="700" fill="{TEXT}">{title}</text>
<text x="82" y="57" font-family="{MONO}" font-size="12" fill="{MUTED}">{escape(sub)}</text>
<circle cx="{w - 34}" cy="{h / 2}" r="15" fill="{COBALT}" fill-opacity=".16" stroke="{AZURE}" stroke-opacity=".5"/>
<path d="M{w - 39} {h / 2 + 5} L{w - 29} {h / 2 - 5} M{w - 36} {h / 2 - 5} H{w - 29} V{h / 2 + 2}" fill="none" stroke="{SKY}" stroke-width="1.8" stroke-linecap="round"/>
"""
    return svg(w, h, body, "", f"{title}: {sub}", defs)


# ------------------------------------------------------------------ section titles + footer
def section(num, title, note, light=False):
    w, h = 900, 64
    TEXT, MUTED, LINE2 = ("#0B1220", "#4B5568", "#D5DCE8") if light else (globals()["TEXT"], globals()["MUTED"], globals()["LINE2"])
    body = f"""
<text x="2" y="30" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{AZURE}">{num}</text>
<text x="34" y="31" font-family="{SANS}" font-size="24" font-weight="800" letter-spacing="-.6" fill="{TEXT}">{escape(title)}</text>
<text x="{34 + len(title) * 24 * 0.56 + 16:.0f}" y="31" font-family="{SANS}" font-size="13.5" fill="{MUTED}">{escape(note)}</text>
<rect x="2" y="48" width="{w - 4}" height="1" fill="{LINE2}"/>
<rect x="2" y="47" width="120" height="3" rx="1.5" fill="url(#sig)"/>
"""
    return svg(w, h, body, "", f"{title}. {note}")


def footer():
    w, h = 900, 120
    defs = (f'<linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{COBALT}" stop-opacity="0"/><stop offset=".5" stop-color="{AZURE}"/><stop offset="1" stop-color="{SKY}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="r" cx=".5" cy="1" r=".6"><stop offset="0" stop-color="{COBALT}" stop-opacity=".35"/><stop offset="1" stop-color="{COBALT}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="fc"><rect width="{w}" height="{h}" rx="18"/></clipPath>')
    body = f"""
<g clip-path="url(#fc)"><rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#r)"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{LINE}"/>
<text x="{w / 2}" y="54" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="800" fill="{TEXT}">Thanks for stopping by.</text>
<text x="{w / 2}" y="80" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">Built by Emmanuel Enne · <tspan fill="{AZURE}">github.com/ennefriday</tspan></text>
<rect x="150" y="{h - 3}" width="{w - 300}" height="3" fill="url(#l)"/>
"""
    return svg(w, h, body, "", "Thanks for stopping by. Built by Emmanuel Enne.", defs)


if __name__ == "__main__":
    save("header", header())
    save("about", about())
    save("flagship-ait", flagship())
    for p in PROJECTS:
        save(f"project-{p['slug']}", card(p))
    save("stack", stack())
    for slug, icon_name, title, sub in CONTACTS:
        save(f"contact-{slug}", contact(icon_name, title, sub))
    for num, title, note, slug in [("01", "Flagship build", "The platform I'm proudest of", "flagship"),
                                   ("02", "More things I've shipped", "Every card opens the site or the code", "projects"),
                                   ("03", "Tools I work with", "Across all of the projects above", "stack"),
                                   ("04", "My year in commits", "", "commits"),
                                   ("05", "Let's work together", "Pick whichever is easiest for you", "contact")]:
        save(f"section-{slug}", section(num, title, note))
        save(f"section-{slug}-light", section(num, title, note, light=True))
    save("footer", footer())
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.stat().st_size // 1024:>5} KB  {f.name}")
