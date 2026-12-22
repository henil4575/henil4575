"""The loom: threads, lettering and shared parts used by build.py.

Every picture is built from rows of short horizontal threads whose ends are
nudged a little, the way color bleeds along the yarn in ikat cloth. Text is
drawn as outlines, so the files need no fonts, scripts or outside services.
"""
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)

# Dye pots -------------------------------------------------------------------
MADDER, MADDER_D = "#A81F35", "#8A152A"
INDIGO, INDIGO_D = "#26337A", "#1B2559"
TURMERIC = "#F2AE24"
LEAF, LEAF_D = "#1F7A5C", "#176149"
IVORY = "#FBEFD8"
PLUM, PLUM_D = "#4B1D4D", "#381339"
WATER = "#35B3AC"
CORAL = "#F0604D"

ROW = 4  # height of one pass of thread


# Threads --------------------------------------------------------------------
def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") or "0"


def weave(shape, y0, y1, seed=1, bleed=2.2, row=ROW):
    """Path data for shape(y) -> [(x0, x1), ...], one stroke for each row."""
    rng = random.Random(seed)
    out, y = [], y0 + row / 2
    while y < y1:
        for a, b in shape(y):
            a += rng.uniform(-bleed, bleed)
            b += rng.uniform(-bleed, bleed)
            if b - a > 0.8:
                out.append(f"M{n(a)} {n(y)}h{n(b - a)}")
        y += row
    return "".join(out)


def thread(color, d, row=ROW, extra=""):
    return f'<path stroke="{color}" stroke-width="{n(row)}" d="{d}"{extra}/>'


def rhomb(cx, cy, hw, hh, q=0):
    def f(y):
        t = 1 - abs(y - cy) / hh
        if t <= 0:
            return []
        dx = hw * t
        if q:
            dx = max(q, round(dx / q) * q)
        return [(cx - dx, cx + dx)]
    return f


def ring(cx, cy, hw, hh, t):
    outer, inner = rhomb(cx, cy, hw, hh), rhomb(cx, cy, hw - t, hh - t * hh / hw)
    def f(y):
        o, i = outer(y), inner(y)
        if o and i:
            return [(o[0][0], i[0][0]), (i[0][1], o[0][1])]
        return o
    return f


def many(fs):
    return lambda y: [r for f in fs for r in f(y)]


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"{extra}/>'


# Lettering ------------------------------------------------------------------
_font = TTFont(HERE / "HindVadodara-SemiBold-latin.ttf")
_cmap, _glyphs, _upm = _font.getBestCmap(), _font.getGlyphSet(), _font["head"].unitsPerEm


def text_width(s, size):
    return sum(_glyphs[_cmap[ord(c)]].width for c in s) * size / _upm


def text(s, x, y, size, fill, anchor="start", extra=""):
    k = size / _upm
    if anchor == "middle":
        x -= text_width(s, size) / 2
    elif anchor == "end":
        x -= text_width(s, size)
    d = []
    for c in s:
        g = _glyphs[_cmap[ord(c)]]
        pen = SVGPathPen(_glyphs, ntos=n)
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        d.append(pen.getCommands())
        x += g.width * k
    return f'<path fill="{fill}" d="{"".join(d)}"{extra}/>'


# Capital letters for the name, as woven shapes on a 112 px body.
LH, ST = 112, 21


def step(v, q=8):
    return round(v / q) * q


def letter(ch):
    H, s = LH, ST
    mid = H / 2
    if ch == "H":
        w = 72
        def f(y):
            d = abs(y - mid)
            if d < 10:
                return [(0, w)]
            if d < 18:
                return [(0, s + 9), (w - s - 9, w)]
            return [(0, s), (w - s, w)]
    elif ch == "E":
        w = 60
        def f(y):
            if y < 20 or y > H - 20:
                return [(0, w - (8 if y in (2, H - 2) else 0))]
            if abs(y - mid) < 10:
                return [(0, w - 12)]
            if y < 28 or y > H - 28:
                return [(0, s + 9)]
            return [(0, s)]
    elif ch == "N":
        w = 90
        def f(y):
            c = s / 2 + step((w - s) * y / H, 6)
            return [(0, s), (max(0, c - 14), min(w, c + 14)), (w - s, w)]
    elif ch == "I":
        w = 21
        def f(y):
            return [(0, w)]
    elif ch == "L":
        w = 57
        def f(y):
            if y > H - 20:
                return [(0, w)]
            if y > H - 28:
                return [(0, s + 9)]
            return [(0, s)]
    elif ch == "P":
        w = 66
        def f(y):
            c = 34
            if y < 68:
                d = abs(y - c)
                e = w - (18 if d > 30 else 9 if d > 24 else 0)
                hole = 18 - d
                if hole > 0:
                    h = max(4, step(hole, 6) * 0.72)
                    return [(0, 36 - h), (36 + h, e)]
                return [(0, e)]
            return [(0, s)]
    elif ch == "A":
        w = 84
        def f(y):
            half = 12 + step((w / 2 - 12) * y / (H * 0.8), 6)
            half = min(half, w / 2)
            a, b = w / 2 - half, w / 2 + half
            d = abs(y - 50)
            if d < 16:
                h = max(3, step(16 - d, 5) * 0.75)
                return [(a, w / 2 - h), (w / 2 + h, b)]
            if y > 86:
                return [(a, a + s), (b - s, b)]
            return [(a, b)]
    elif ch == "T":
        w = 68
        def f(y):
            if y < 20:
                return [(0, w)]
            if y < 28:
                return [(0, 9), (w / 2 - s / 2 - 8, w / 2 + s / 2 + 8), (w - 9, w)]
            return [(w / 2 - s / 2, w / 2 + s / 2)]
    return w, f


GAP, SPACE = 14, 36


def word_width(word):
    return sum(letter(c)[0] for c in word) + GAP * (len(word) - 1)


def word(word_, x, y, seed, scale=1.0):
    """Ivory letters over a dark bleed, with turmeric in the counters."""
    halo, face, dots = [], [], []
    for i, c in enumerate(word_):
        w, f = letter(c)
        def placed(yy, f=f, x=x, grow=0):
            return [(x + a - grow, x + b + grow) for a, b in f(yy - y)]
        halo.append(weave(lambda yy: placed(yy, grow=5), y, y + LH, seed + i, 3.5))
        face.append(weave(placed, y, y + LH, seed + 50 + i, 1.2))
        if c == "P":
            dots.append(rhomb(x + 36, y + 34, 7, 9))
        if c == "A":
            dots.append(rhomb(x + w / 2, y + 50, 7, 9))
        x += w + GAP
    out = thread(MADDER_D, "".join(halo)) + thread(IVORY, "".join(face), 3.8)
    if dots:
        out += thread(TURMERIC, weave(many(dots), y, y + LH, seed, 1))
    return out


# Shared parts ---------------------------------------------------------------
TEXTURE = (
    '<pattern id="tx" width="4" height="4" patternUnits="userSpaceOnUse">'
    '<path d="M0 .5h4" stroke="#000" stroke-opacity=".13"/>'
    '<path d="M.5 0v4" stroke="#fff" stroke-opacity=".07"/></pattern>'
    '<linearGradient id="sh"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
    '<stop offset=".5" stop-color="#fff" stop-opacity=".15"/>'
    '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
)
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(name, w, h, label, body, css="", defs=""):
    doc = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'fill="none" role="img" aria-label="{label}"><title>{label}</title>'
        f"<style>{css}{CALM}</style><defs>{TEXTURE}{defs}</defs>{body}</svg>\n"
    )
    (OUT / f"{name}.svg").write_text(doc)
    print(f"{name:22}{len(doc) / 1024:7.1f} KB")


def border(y, w, ground, colors, seed, pitch=36, h=36, pulse=True):
    """A strip of nested diamonds whose centres light up one after another."""
    count = max(1, round(w / pitch))
    pitch = w / count
    cy = y + h / 2
    out = [rect(0, y, w, h, ground)]
    layers = {}
    for i in range(count):
        cx = (i + 0.5) * pitch
        layers.setdefault(colors[i % len(colors)], []).append(rhomb(cx, cy, pitch * 0.44, h * 0.42))
    for c, fs in layers.items():
        out.append(thread(c, weave(many(fs), y, y + h, seed, 1.6)))
    out.append(thread(ground, weave(many([rhomb((i + 0.5) * pitch, cy, pitch * 0.27, h * 0.27) for i in range(count)]), y, y + h, seed + 1, 1.2)))
    for i in range(count):
        d = weave(rhomb((i + 0.5) * pitch, cy, 5.5, 7), y, y + h, seed + 2 + i, 0.6)
        extra = f' class="lit" style="animation-delay:{n(i * 0.11)}s"' if pulse else ""
        out.append(thread(IVORY, d, extra=extra))
    return "".join(out)


LIT = "@keyframes lit{0%,55%,100%{opacity:1}22%{opacity:.12}}.lit{animation:lit 3.6s ease-in-out infinite}"


def stripe(y, w, color, h=4):
    return rect(0, y, w, h, color)


def finish(w, h, y=0):
    """Thread texture and a slow sheen, like light moving over silk."""
    return (
        rect(0, y, w, h, "url(#tx)")
        + f'<g clip-path="url(#cl)"><path class="sheen" fill="url(#sh)" d="M-260 {y}h200l-60 {h}h-200z"/></g>'
    )


def sheen(w, t=9, delay=0):
    return (
        f"@keyframes sheen{{0%,35%{{transform:translateX(0)}}100%{{transform:translateX({w + 420}px)}}}}"
        f".sheen{{animation:sheen {t}s ease-in-out {delay}s infinite}}"
    )


def clip(w, h, y=0):
    return f'<clipPath id="cl"><rect y="{y}" width="{w}" height="{h}"/></clipPath>'
