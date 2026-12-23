"""Draws every animated picture on the profile into ../assets.

    pip install fonttools
    python tools/build.py
"""
import random

from loom import *  # noqa: F403


# Hero -----------------------------------------------------------------------
def hero(mobile=False):
    W = 440 if mobile else 846
    B = 36                                   # border height
    lines = ["HENIL", "PATEL"] if mobile else ["HENIL PATEL"]
    size = 25 if mobile else 29
    top = B + 8
    name_y = top + (24 if mobile else 32)
    name_h = LH * len(lines) + 20 * (len(lines) - 1)
    say_y = name_y + name_h + (46 if mobile else 50)
    field_h = step(say_y + 26 - top, 4)
    bottom = top + field_h
    H = bottom + 8 + B                       # end of the cloth
    total = H + 40

    # Field: dark lattice, then the name.
    P = W / (4 if mobile else 7)
    rings, seeds = [], []
    rows = int(field_h / P) + 2
    for j in range(-1, rows * 2):
        for i in range(-1, int(W / P) + 2):
            cx = i * P + (P / 2 if j % 2 else 0)
            cy = top + field_h / 2 + (j - rows + 0.5) * P / 2
            rings.append(ring(cx, cy, P / 2, P / 2, 7))
            seeds.append(rhomb(cx, cy, 9, 11))
    def inside(f):
        return lambda y: [(max(12, a), min(W - 12, b)) for a, b in f(y) if b > 12 and a < W - 12]
    cloth = [rect(0, 0, W, H, MADDER)]
    cloth.append(thread(MADDER_D, weave(inside(many(rings)), top, bottom, 7, 2)))
    cloth.append(thread(MADDER_D, weave(inside(many(seeds)), top, bottom, 8, 1.5)))
    for k, line in enumerate(lines):
        parts = line.split(" ")
        width = sum(word_width(p) for p in parts) + SPACE * (len(parts) - 1)
        x = (W - width) / 2
        for p in parts:
            cloth.append(word(p, x, name_y + k * (LH + 20), 100 + 20 * k + len(cloth)))
            x += word_width(p) + SPACE
    # Selvedges and borders.
    for x0, c in ((0, LEAF), (6, TURMERIC), (W - 12, TURMERIC), (W - 6, LEAF)):
        cloth.append(rect(x0, 0, 6, H, c))
    colors = [TURMERIC, CORAL, WATER]
    cloth += [border(0, W, INDIGO, colors, 11), stripe(B, W, TURMERIC), stripe(B + 4, W, INDIGO_D)]
    cloth += [stripe(bottom, W, INDIGO_D), stripe(bottom + 4, W, TURMERIC), border(bottom + 8, W, INDIGO, colors, 12)]

    # "I build ..." line, re-woven every three seconds.
    says = ["I build full-stack web apps", "I build machine learning systems",
            "I build analytics dashboards", "I build tested CI/CD pipelines"]
    say, clips = [], []
    for i, s in enumerate(says):
        tw = text_width(s, size)
        x0 = (W - tw) / 2
        clips.append(f'<clipPath id="s{i}"><rect class="say" style="transform-origin:{n(x0 - 6)}px 0;animation-delay:{i * 3 + 4.4:.1f}s" '
                     f'x="{n(x0 - 6)}" y="{n(say_y - size)}" width="{n(tw + 12)}" height="{n(size * 1.5)}"'
                     + (' transform="scale(0 1)"' if i else "") + "/></clipPath>")
        say.append(f'<g clip-path="url(#s{i})">'
                   + text(s, x0, say_y, size, IVORY, extra=f' stroke="{MADDER_D}" stroke-width="7" stroke-linejoin="round" paint-order="stroke"') + "</g>")

    # The shuttle runs back and forth; the cloth appears behind it.
    BAND = 16
    d, y, right = f"M0 {BAND / 2}", BAND / 2, True
    while True:
        d += f"H{W if right else 0}"
        y, right = y + BAND, not right
        if y - BAND / 2 >= H:
            break
        d += f"V{n(y)}"
    weave_t = 4.2
    shuttle = (
        '<g class="shuttle"><path fill="#6B3A1E" d="M-46 0Q-24-13 0-13T46 0Q24 13 0 13T-46 0z"/>'
        f'<path fill="{IVORY}" d="M-22-5h44v10h-44z"/>'
        f'<path stroke="{CORAL}" stroke-width="2" d="M-18-5v10M-12-5v10M-6-5v10M0-5v10M6-5v10M12-5v10M18-5v10"/></g>'
    )
    warp = "".join(f"M{n(4 + i * 8)} 0V{H + 6}" for i in range(int(W / 8)))

    # Fringe.
    fringe, count = [], round(W / 20)
    fc = [CORAL, TURMERIC, WATER]
    for i in range(count):
        x = (i + 0.5) * W / count
        fringe.append(
            f'<g class="sway" style="transform-origin:{n(x)}px {H}px;animation-delay:{n(-i * 0.13)}s">'
            f'<path stroke="{fc[i % 3]}" stroke-width="2" stroke-linecap="round" d="M{n(x - 7)} {H - 1}L{n(x)} {H + 10}L{n(x + 7)} {H - 1}'
            f'M{n(x)} {H + 10}q-1 12-5 25M{n(x)} {H + 10}v27M{n(x)} {H + 10}q1 12 5 25"/>'
            f'<circle cx="{n(x)}" cy="{H + 10}" r="3.6" fill="{fc[i % 3]}"/></g>')

    css = (
        LIT + sheen(W, 9, weave_t)
        + f"@keyframes weave{{from{{stroke-dashoffset:1000}}to{{stroke-dashoffset:0}}}}.wv{{animation:weave {weave_t}s linear .3s both}}"
        + "@keyframes fly{0%{offset-distance:0%;opacity:1}97%{opacity:1}100%{offset-distance:100%;opacity:0}}"
        + f".shuttle{{opacity:0;offset-path:path('{d}');offset-rotate:0deg;animation:fly {weave_t}s linear .3s both}}"
        + f"@keyframes done{{to{{mask:none}}}}.cloth{{animation:done .1s linear {weave_t + 0.4}s both}}"  # drop the mask once it is all woven
        + f".warp{{opacity:0;animation:warp {weave_t + 1}s linear both}}@keyframes warp{{0%,90%{{opacity:.8}}100%{{opacity:0}}}}"
        + "@keyframes say{0%{transform:scaleX(0)}7%,23%{transform:scaleX(1)}25%,100%{transform:scaleX(0)}}.say{animation:say 12s linear infinite both}"
        + "@keyframes sway{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(6deg)}}.sway{animation:sway 3.4s ease-in-out infinite}"
    )
    defs = (clip(W, H) + "".join(clips)
            + f'<mask id="wm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><path class="wv" d="{d}" stroke="#fff" stroke-width="{BAND + 1}" stroke-linecap="square" pathLength="1000" stroke-dasharray="1000 1000"/></mask>')
    body = (
        "".join(fringe)
        + f'<path class="warp" stroke="{CORAL}" stroke-width="1.5" d="{warp}"/>'
        + f'<g class="cloth" mask="url(#wm)">{"".join(cloth)}{finish(W, H)}</g>'
        + "".join(say) + shuttle
    )
    svg("hero-mobile" if mobile else "hero", W, total,
        "Henil Patel, woven into cloth by a moving shuttle. I build full-stack web apps, machine learning systems, analytics dashboards and tested CI/CD pipelines.",
        body, css, defs)


# Shapes ---------------------------------------------------------------------
def oval(cx, cy, rx, ry):
    return lambda y: [(cx - rx * k, cx + rx * k)] if abs(y - cy) < ry and (k := (1 - ((y - cy) / ry) ** 2) ** 0.5) else []


def box(x, y, w, h):
    return lambda yy: [(x, x + w)] if y <= yy < y + h else []


# Project bands --------------------------------------------------------------
BH = 208


def size(mobile):
    return 440 if mobile else 846


def frame(name, mobile, label, ground, edge, art, css="", defs="", top=None, h=BH):
    """A cloth band: ground, art, then a narrow woven edge at both ends."""
    W = size(mobile)
    strip = ""
    for y in (0, h - 12):
        if y == 0 and top is not None:
            strip += top
            continue
        count = round(W / 18)
        p, base = W / count, y if y == 0 else y + 12
        teeth = lambda yy: [((i + 0.5) * p - t, (i + 0.5) * p + t) for i in range(count) for t in [p / 2 * (1 - abs(yy - base) / 13)]]
        strip += rect(0, y, W, 12, edge[0]) + thread(edge[1], weave(teeth, y, y + 12, 5, 0.4, 3), 3.1)
    body = f'<g clip-path="url(#cl)">{rect(0, 0, W, h, ground)}{art}{strip}</g>{rect(0, 0, W, h, "url(#tx)")}'
    svg(name + ("-mobile" if mobile else ""), W, h, label, body, css, clip(W, h) + defs)


def frames(name, points):
    return f"@keyframes {name}{{" + "".join(f"{n(p)}%{{{rule}}}" for p, rule in points) + "}"


# ShopSphere: fruit hops along the counter and into the basket.
def disc(r):
    return lambda y: [(-(r * r - y * y) ** 0.5, (r * r - y * y) ** 0.5)] if abs(y) < r else []


def clipped(f, g):
    def h(y):
        return [(max(a, c), min(b, d)) for a, b in f(y) for c, d in g(y) if min(b, d) > max(a, c)]
    return h


def fruit(kind, seed):
    R, r = 24, 3
    def w(f, c, bleed=0.7):
        return thread(c, weave(f, -30, 30, seed, bleed, r), r + 0.2)
    leaf = w(lambda y: [(1, 13)] if -29 < y < -24 else [(0, 4)] if -25 < y < -20 else [], "#9BD770")
    if kind == "orange":
        return w(disc(R), "#F58A1F") + w(clipped(disc(R - 5), lambda y: [(-18, -9)] if -12 < y < 4 else []), "#FFC27A") + leaf
    if kind == "apple":
        return w(disc(R), "#D8253A") + w(clipped(disc(R - 5), lambda y: [(-17, -10)] if -12 < y < 3 else []), "#FF8E8E") + leaf
    if kind == "melon":
        half = lambda rr: clipped(disc(rr), lambda y: [(-40, 40)] if y > -6 else [])
        pips = many([rhomb(x, y, 2.4, 3) for x, y in ((-12, 0), (0, 0), (12, 0), (-6, 8), (6, 8))])
        return w(half(R + 4), "#9BD770") + w(half(R + 1), IVORY) + w(half(R - 2), CORAL) + w(pips, PLUM_D, 0)
    if kind == "lime":
        spokes = lambda y: [(-1.5, 1.5)] if abs(y) > 3 else [(-19, 19)]
        diag = lambda y: [(y - 1.5, y + 1.5), (-y - 1.5, -y + 1.5)] if abs(y) < 14 else []
        return w(disc(R - 2), "#5DB04A") + w(disc(R - 6), "#D9F0A3") + w(clipped(many([spokes, diag]), disc(R - 6)), "#8CCB5E", 0)
    if kind == "plum":
        return w(disc(R - 1), PLUM) + w(clipped(disc(R - 6), lambda y: [(-15, -8)] if -12 < y < 4 else []), "#A569A8") + leaf
    return w(lambda y: [(-20 * (1 - (y / 26) ** 2) ** 0.5 - 2, 20 * (1 - (y / 26) ** 2) ** 0.5 + 2)] if abs(y) < 26 else [], TURMERIC) \
        + w(clipped(disc(16), lambda y: [(-14, -7)] if -10 < y < 4 else []), "#FFE08A")


def shopsphere(m):
    W, T, floor = size(m), 7.2, 172
    bx, bw, rim = W - (96 if m else 150), 124, 104
    art = []
    # Shelves behind the counter.
    back = many([rhomb((i + 0.5) * 47, 118, 20, 34) for i in range(int(W / 47) + 1)])
    art.append(thread(LEAF_D, weave(back, 60, 168, 3)))
    # Awning.
    top, count = [], round(W / 47)
    p = W / count
    for c, k in ((IVORY, 0), (MADDER, 1)):
        fs = []
        for i in range(k, count, 2):
            x = i * p
            fs.append(lambda y, x=x: [(x, x + p)] if y < 32 else [(x + (y - 32) * 1.1, x + p - (y - 32) * 1.1)] if y < 50 else [])
        top.append(thread(c, weave(many(fs), 0, 52, 4 + k, 1)))
    top.append(rect(0, 0, W, 7, TURMERIC))
    # Counter.
    art.append(rect(0, floor, W, 40, "#8A4B22") + rect(0, floor, W, 5, TURMERIC))
    # Basket: handle behind the fruit, body in front of it.
    handle = lambda y: [(a, b) for a, b in ring(bx, rim + 6, 54, 62, 9)(y) if y < rim]
    art.append(f'<g class="bump">{thread("#B8722C", weave(handle, 40, rim, 6, 1))}</g>')
    kinds = ["orange", "lime", "apple", "lemon", "melon", "plum"]
    travel = bx + 60
    for i, k in enumerate(kinds):
        t = n(-T * i / len(kinds))
        rest = n(travel * (i + 0.45) / len(kinds))
        art.append(f'<g class="go" style="--x:{rest}px;animation-delay:{t}s"><g class="hop" style="animation-delay:{t}s">'
                   f'<g class="spin" style="animation-delay:{t}s">{fruit(k, 20 + i)}</g></g></g>')
    def body_(y):
        s = (y - rim) * 0.16
        return [(bx - bw / 2 + s, bx + bw / 2 - s)] if y > rim else []
    slats_a = lambda y: [(max(a, x), min(b, x + 11)) for a, b in body_(y) for x in
                         [bx - bw / 2 + j * 22 + (11 if int((y - rim) / 8) % 2 else 0) for j in range(-1, 7)] if min(b, x + 11) > max(a, x)]
    art.append('<g class="bump">' + thread("#8F5520", weave(body_, rim, floor, 7, 1)) + thread("#D9923F", weave(slats_a, rim, floor, 8, 0.5))
               + thread(TURMERIC, weave(lambda y: [(bx - bw / 2 - 5, bx + bw / 2 + 5)], rim - 4, rim + 8, 9, 1)) + "</g>")
    up, down = "animation-timing-function:cubic-bezier(.2,.65,.45,1)", "animation-timing-function:cubic-bezier(.55,0,.8,.35)"
    Y = lambda v: f"transform:translateY({v}px)"
    g = floor - 25
    css = (
        frames("go", [(0, "transform:translateX(-40px)"), (100, f"transform:translateX({n(bx)}px)")])
        + frames("hop", [(0, f"{Y(g)};{up}"), (12, f"{Y(g - 52)};{down}"), (24, f"{Y(g)};{up}"), (36, f"{Y(g - 46)};{down}"),
                         (48, f"{Y(g)};{up}"), (60, f"{Y(g - 52)};{down}"), (72, f"{Y(g)};{up}"), (87, f"{Y(62)};{down}"), (100, Y(138))])
        + frames("spin", [(0, "transform:rotate(-200deg)"), (100, "transform:rotate(360deg)")])
        + frames("bump", [(0, "transform:scale(1.05,.93)"), (22, "transform:scale(.985,1.03)"), (40, "transform:none"), (100, "transform:none")])
        + f".go{{transform:translateX(var(--x));animation:go {T}s linear infinite}}.hop{{transform:translateY({g}px);animation:hop {T}s infinite}}"
        + f".spin{{animation:spin {T}s linear infinite}}.bump{{transform-origin:{bx}px {floor}px;animation:bump {n(T / 6)}s ease-out infinite}}"
    )
    frame("shopsphere", m, "Oranges, limes, apples and melon hop along a shop counter and into a basket.",
          LEAF, (TURMERIC, MADDER), "".join(art), css, top="".join(top))


# Anomaly detection: identical frames scroll past; one is torn, and is caught.
def anomaly(m):
    W, T, count, pitch, bad = size(m), 14, 8, 104, 5
    loop, cy, half = count * pitch, 74, 44
    s = ((bad + 0.5) * pitch - W / 2) % loop / loop * 100
    art, strip = [], []
    for i in range(count * (2 if W <= loop else 3)):
        cx = (i + 0.5) * pitch
        torn = i % count == bad
        rng = random.Random(40 + i % count)
        slip = {}
        def shift(f, torn=torn, rng=rng, slip=slip):
            def g(y):
                k = int((y - cy + 60) / 12)
                if torn and k not in slip:
                    slip[k] = rng.choice((-19, -11, 9, 17))
                return [(a + slip.get(k, 0), b + slip.get(k, 0)) for a, b in f(y)]
            return g
        box = lambda y, cx=cx: [(cx - half, cx + half)]
        inside = lambda f: clipped(shift(f), box)
        fill, ink, core = (MADDER_D, CORAL, IVORY) if torn else (INDIGO_D, WATER, TURMERIC)
        strip.append(rect(cx - half, cy - half, 2 * half, 2 * half, fill))
        corners = many([rhomb(cx + a * half, cy + b * half, 20, 20) for a in (-1, 1) for b in (-1, 1)])
        strip.append(thread(ink, weave(inside(many([ring(cx, cy, 38, 38, 9), corners])), cy - half, cy + half, 50, 0.9)))
        strip.append(thread(core, weave(inside(rhomb(cx, cy, 20, 20)), cy - half, cy + half, 51, 0.9)))
        strip.append(thread(fill, weave(inside(rhomb(cx, cy, 8, 8)), cy - half, cy + half, 52, 0.5)))
    span = loop * (2 if W <= loop else 3)
    holes = "".join(f"M{n(x * 13 + 3)} {y}h7" for y in (22, 126) for x in range(int(span / 13)))
    strip.append(f'<path stroke="{IVORY}" stroke-opacity=".5" stroke-width="5" d="{holes}"/>')
    # Score trace: quiet, with one spike per pass, scrolling with the film.
    rng, base = random.Random(9), 178
    pts = []
    for j in range(int(loop / 8)):
        x = j * 8
        d = abs(x - (bad + 0.5) * pitch)
        pts.append((x, base - rng.uniform(0, 5) - (34 * max(0, 1 - d / 34) if d < 34 else 0)))
    trace = "M" + "L".join(f"{n(x + k * loop)} {n(y)}" for k in range(int(span / loop)) for x, y in pts)
    art.append(f'<g class="film">{"".join(strip)}<path stroke="{CORAL}" stroke-width="3.5" stroke-linejoin="round" d="{trace}"/></g>')
    # The detector window.
    c = W / 2
    q = f"M{n(c - 52)} {cy - 34}v-18h18M{n(c + 34)} {cy - 52}h18v18M{n(c + 52)} {cy + 34}v18h-18M{n(c - 34)} {cy + 52}h-18v-18"
    art.append(f'<path stroke="{IVORY}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="4 5" d="M{n(c)} 132V194"/>')
    art.append(f'<g class="eye"><path stroke="{IVORY}" stroke-width="5" d="{q}"/></g>')
    art.append(f'<g class="hit"><path stroke="{TURMERIC}" stroke-width="8" d="{q}"/>'
               f'<g class="dot"><circle cx="{n(c)}" cy="176" r="7" fill="{TURMERIC}"/><circle class="echo" cx="{n(c)}" cy="176" r="7" stroke="{TURMERIC}" stroke-width="3"/></g></g>')
    w = 5.5
    css = (
        frames("film", [(0, "transform:translateX(0)"), (100, f"transform:translateX(-{loop}px)")])
        + frames("hit", [(0, "opacity:0;transform:scale(1.25)"), (s - w, "opacity:0;transform:scale(1.25)"), (s - w + 1.6, "opacity:1;transform:none"),
                         (s + w - 1.6, "opacity:1;transform:none"), (s + w, "opacity:0;transform:scale(1.1)"), (100, "opacity:0;transform:scale(1.25)")])
        + frames("eye", [(0, "opacity:1"), (s - w, "opacity:1"), (s - w + 1, "opacity:0"), (s + w - 1, "opacity:0"), (s + w, "opacity:1"), (100, "opacity:1")])
        + "@keyframes echo{0%{r:7px;opacity:1}100%{r:24px;opacity:0}}.echo{animation:echo 1s ease-out infinite}"
        + frames("dot", [(0, "transform:none")] + [(s + u / loop * 100, f"transform:translateY({n(-34 * (1 - abs(u) / 34))}px)") for u in (-34, -17, 0, 17, 34)] + [(100, "transform:none")])
        + f".dot{{transform:translateY(-34px);animation-name:dot}}"
        + f".film,.hit,.eye,.dot{{animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:linear;animation-delay:{n(-T * (s - 18) / 100)}s}}"
        + f".film{{transform:translateX({n(-loop * s / 100)}px);animation-name:film}}.eye{{opacity:0;animation-name:eye}}"
        + f".hit{{transform-origin:{n(c)}px {cy}px;animation-name:hit}}"
    )
    frame("anomaly-detection", m, "A film strip of matching woven patterns scrolls through a detector. One frame is torn, the score spikes and the frame is flagged.",
          INDIGO, (TURMERIC, INDIGO_D), "".join(art), css)


# E-commerce analytics: a chart of the project's own data, woven bar by bar.
# Sums of "Total Revenue" by category over the 240 orders in backend/data.csv.
REVENUE = [("Electronics", 34982), ("Home appliances", 18646), ("Sports", 14327),
           ("Clothing", 8129), ("Beauty", 2622), ("Books", 1862)]


def sales(m):
    W, H, T = size(m), 236, 10
    fs, line, y0 = (18 if m else 21), 27, 56
    x0 = 160 if m else 214
    room = W - x0 - (94 if m else 110)
    art = [text("Revenue by category, January to August 2024", 18 if m else 40, 40, 18 if m else 20, PLUM_D)]
    css = ""
    for i, (label, value) in enumerate(REVENUE):
        y, w = y0 + i * line, room * value / REVENUE[0][1]
        base = y + fs * 0.86
        art.append(text(label, x0 - 14, base, fs, PLUM_D, "end"))
        bar = weave(lambda yy: [(x0, x0 + w)], y, y + 20, 30 + i, 0)
        art.append(f'<g class="b b{i}">{thread(INDIGO, bar, 3.7)}</g>')
        art.append(f'<g class="v v{i}" transform="translate({n(x0 + w)} 0)">{text(f"${value / 1000:.1f}k", 22, base, fs, PLUM_D)}</g>')
        art.append(f'<g class="s s{i}" style="--w:{n(w)}px"><path fill="{IVORY}" stroke="{INDIGO_D}" stroke-width="2.5" d="M{x0 - 11} {y + 10}l11-9 11 9-11 9z"/></g>')
        a, b = 4 + i * 5, 4 + i * 5 + 9
        ease = "animation-timing-function:cubic-bezier(.3,.1,.2,1)"
        css += frames(f"b{i}", [(0, "transform:scaleX(0)"), (a, f"transform:scaleX(0);{ease}"), (b, "transform:scaleX(1)"), (94, f"transform:scaleX(1);{ease}"), (100, "transform:scaleX(0)")])
        css += frames(f"s{i}", [(0, "transform:none"), (a, f"transform:none;{ease}"), (b, f"transform:translateX({n(w)}px)"), (94, f"transform:translateX({n(w)}px);{ease}"), (100, "transform:none")])
        css += frames(f"v{i}", [(0, "opacity:0"), (b - 2, "opacity:0"), (b + 1, "opacity:1"), (92, "opacity:1"), (94, "opacity:0"), (100, "opacity:0")])
        css += f".b{i}{{animation-name:b{i}}}.s{i}{{animation-name:s{i}}}.v{i}{{animation-name:v{i}}}"
    art.append(f'<path stroke="{PLUM_D}" stroke-width="2.5" d="M{x0} {y0 - 3}V{y0 + 6 * line - 3}"/>')
    css = f".b,.s,.v{{animation-duration:{T}s;animation-iteration-count:infinite}}.b{{transform-origin:{x0}px 0}}.s{{transform:translateX(var(--w))}}" + css
    label = "Bars woven from the project's data, revenue by category from January to August 2024: " + ", ".join(f"{k} ${v / 1000:.1f}k" for k, v in REVENUE)
    frame("sales-analytics", m, label, TURMERIC, (PLUM, CORAL), "".join(art), css, h=H)


# HistoriAI: a chat about heritage sites, each answer arriving with a picture.
def hole(f, r):
    """The shape f with a round hole of radius r at the origin."""
    gap = oval(0, 0, r, r)
    return lambda y: [p for a, b in f(y) for p in ([(a, gap(y)[0][0]), (gap(y)[0][1], b)] if gap(y) else [(a, b)])]


def slab(x, y, w, h):
    """A block with stepped corners."""
    def f(yy):
        edge = min(yy - y, y + h - yy)
        if edge < 0:
            return []
        i = 9 if edge < 4 else 4 if edge < 8 else 0
        return [(x + i, x + w - i)]
    return f


PIC = 150  # height of a picture in the chat


def paint(f, color, seed=1, bleed=0.5):
    return thread(color, weave(f, 0, PIC, seed, bleed, 3), 3.1)


def onion(cx, top, r, h):
    """A bulbous dome that starts as a point at the top."""
    def f(y):
        t = (y - top) / h
        if not 0 <= t < 1:
            return []
        k = (t / 0.3) ** 1.7 * 0.66 if t < 0.3 else 0.66 + 0.34 * (1 - ((0.64 - t) / 0.34) ** 2) if t < 0.64 else 1 - 0.2 * ((t - 0.64) / 0.36) ** 1.6
        return [(cx - r * k, cx + r * k)]
    return f


def taj_mahal(w):
    c, white, shade, dark = w / 2, "#FFF6E4", "#E9CFAE", "#8B4A55"
    out = [rect(0, 0, w, 40, "#EE7B5B"), rect(0, 40, w, 34, "#F49A62"), rect(0, 74, w, 48, "#F9BE74")]
    out.append(paint(oval(c + 58, 62, 17, 17), "#FFE2A0"))
    out.append(rect(0, 122, w, 28, "#3D8B57") + rect(c - 26, 122, 52, 28, "#38A9A6"))
    out.append(paint(many([rhomb(c + s * k, 124, 6, 17) for s in (-1, 1) for k in (44, 60, 76)]), "#1F5E3F"))
    for x in (c - 88, c + 88):
        out.append(paint(many([box(x - 4, 50, 8, 66), box(x - 7, 70, 14, 3), box(x - 7, 92, 14, 3), onion(x, 36, 6, 14)]), white))
    out.append(paint(many([box(c - 100, 112, 200, 10)]), shade))
    out.append(paint(many([box(c - 52, 72, 104, 41), box(c - 18, 64, 36, 9)]), white))
    out.append(paint(many([onion(c, 18, 27, 48), onion(c - 36, 52, 11, 21), onion(c + 36, 52, 11, 21), box(c - 1.5, 8, 3, 12)]), white))
    arch = lambda x, top, r, base: lambda y: [(x - r * min(1, ((y - top) / r) ** 0.6), x + r * min(1, ((y - top) / r) ** 0.6))] if top < y < base else []
    out.append(paint(box(c - 19, 72, 38, 41), shade) + paint(arch(c, 78, 12, 113), dark))
    out.append(paint(many([arch(c + s * 36, y, 6, y + 16) for s in (-1, 1) for y in (76, 96)]), dark))
    out.append(f'<path class="glint" stroke="#FFF6E4" stroke-width="3" d="M{n(c - 18)} 131h16M{n(c + 2)} 131h14M{n(c - 10)} 138h22M{n(c - 20)} 144h12M{n(c + 6)} 144h14"/>')
    return "".join(out)


def somnath(w):
    c, stone, shade, dark = w / 2 - 26, "#F0C080", "#D49A55", "#7A4326"
    out = [rect(0, 0, w, 60, "#4FB3BF"), rect(0, 60, w, 42, "#8FD0C8"), rect(0, 102, w, 20, "#1C7F86")]
    out.append(f'<path class="glint" stroke="#BFEDE6" stroke-width="3" d="' + "".join(f"M{x} {y}h18" for y, o in ((107, 0), (113, 17), (119, 6)) for x in range(o, int(w), 44)) + '"/>')
    out.append(rect(0, 122, w, 28, "#E5B36B"))
    def spire(cx, top, half, base=122):
        def f(y):
            t = (y - top) / (base - top)
            return [(cx - half * t ** 0.55, cx + half * t ** 0.55)] if 0 < t < 1 else []
        return f
    # Hall with its stepped roof, then the tower with smaller towers on its shoulders.
    hall = lambda y: [(c + 20, c + 118 - max(0, 92 - y) * 1.25)] if 58 < y < 122 else []
    roof = lambda y: [(c + 74 - (y - 56) * 1.2, c + 74 + (y - 56) * 1.2)] if 56 < y < 92 else [(c + 24, c + 120)] if 92 <= y < 122 else []
    out.append(paint(roof, shade) + paint(lambda y: roof(y) if int(y / 6) % 2 else [], stone, 2))
    out.append(paint(many([box(c + 40 + i * 19, 97, 10, 26) for i in range(4)]), dark))
    out.append(paint(many([spire(c - 27, 56, 19), spire(c + 27, 56, 19)]), shade, 3))
    tower = spire(c, 18, 37)
    out.append(paint(tower, stone, 4) + paint(lambda y: tower(y) if int(y / 3) % 4 == 0 else [], shade, 5))
    out.append(paint(many([box(c - 3, 26, 6, 70)]), shade, 6) + paint(many([oval(c, 18, 9, 5), box(c - 2, 4, 3, 14)]), "#F7D9A0", 7))
    out.append(paint(lambda y: [(c - 9, c + 9)] if 101 < y < 122 else [(c - 5, c + 5)] if 96 < y <= 101 else [], dark, 8))
    out.append(f'<g class="flag" style="transform-origin:{n(c)}px 8px"><path fill="{CORAL}" d="M{n(c + 1)} 2l26 6-26 7z"/></g>')
    out.append(paint(box(c - 52, 122, 180, 5), shade, 9))
    return "".join(out)


def konark(w):
    c, stone, shade, dark = w / 2, "#F3C98B", "#B87A45", "#6B3A2A"
    out = [rect(0, 0, w, 46, "#F2A03D"), paint(oval(c + 70, 40, 26, 26), "#FFE08A")]
    out.append(rect(0, 40, w, 110, "#8E5233"))
    out.append(paint(many([box(0, y, w, 3) for y in (40, 52, 128, 140)]), shade))
    out.append(paint(many([rhomb(x, 47, 5, 5) for x in range(8, int(w), 16)] + [rhomb(x, 135, 5, 5) for x in range(8, int(w), 16)]), shade, 2))
    out.append(paint(many([box(x, 62, 12, 58) for x in range(int(c) % 24 - 6, int(w), 24)]), "#7A432B", 3))
    ring_ = lambda r0, r1, col, seed: thread(col, weave(hole(oval(0, 0, r1, r1), r0), -64, 64, seed, 0.5, 3), 3.1)
    spokes = "".join(f'<g transform="rotate({k * 45})"><path stroke="{stone}" stroke-width="7" d="M0-12V-46"/><path fill="{stone}" d="M0-39l8 9-8 9-8-9z"/><path fill="{dark}" d="M0-34l3.500 4-3.500 4-3.500-4z"/></g>'
                     f'<path stroke="{shade}" stroke-width="3" d="M0-12V-46" transform="rotate({k * 45 + 22.5})"/>' for k in range(8))
    beads = "".join(f'<circle r="2.6" cy="-52.500" fill="{dark}" transform="rotate({k * 15})"/>' for k in range(24))
    out.append(f'<g transform="translate({n(c)} 82)"><circle r="62" fill="{dark}"/><g class="wheel">{ring_(46, 59, stone, 4)}{beads}{spokes}{ring_(6, 15, stone, 5)}<circle r="6" fill="{dark}"/></g></g>')
    return "".join(out)


SITES = [
    ("Taj Mahal", "the Taj Mahal", "Agra, Uttar Pradesh", ["Built by Shah Jahan in memory", "of his wife, Mumtaz Mahal."], taj_mahal),
    ("Somnath Temple", "the Somnath Temple", "Prabhas Patan, Gujarat", ["Rebuilt many times over the", "centuries, most recently in 1951."], somnath),
    ("Konark Sun Temple", "the Konark Sun Temple", "Konark, Odisha", ["A 13th-century temple shaped", "like the sun god's chariot."], konark),
]


def historiai(m):
    W, H, T = size(m), 446 if m else 320, 27
    bx, by = (14, 82) if m else (102, 80)
    bw = W - 28 if m else 640
    bh = 290 if m else 172
    pw = bw - 22 if m else 252
    px, py = bx + 11, by + 11
    art = [thread(PLUM_D, weave(many([ring((i + 0.5) * 72, (j + 0.5) * 112, 36, 56, 7) for i in range(int(W / 72) + 1) for j in range(5)]), 12, H - 12, 3))]
    # The assistant.
    ax, ay = (35, 47) if m else (54, by + 36)
    r = 21 if m else 36
    art.append(thread(TURMERIC, weave(rhomb(ax, ay, r, r), ay - r, ay + r, 2, 0.6, 3), 3.1) + thread(MADDER, weave(rhomb(ax, ay, r * 0.8, r * 0.8), ay - r, ay + r, 3, 0.4, 3), 3.1)
               + thread(IVORY, weave(rhomb(ax, ay, r * 0.66, r * 0.66), ay - r, ay + r, 4, 0.4, 3), 3.1))
    e = r / 36
    art.append(f'<g class="blink" style="transform-origin:{ax}px {n(ay - 3 * e)}px">{rect(ax - 9 * e, ay - 7 * e, 6 * e, 8 * e, INDIGO_D)}{rect(ax + 3 * e, ay - 7 * e, 6 * e, 8 * e, INDIGO_D)}</g><path stroke="{MADDER}" stroke-width="{n(3 * e)}" d="M{n(ax - 8 * e)} {n(ay + 5 * e)}q{n(8 * e)} {n(8 * e)} {n(16 * e)} 0"/>')
    fs, defs = (20 if m else 21), []
    for k, (name, asked, place, fact, draw) in enumerate(SITES):
        d = f'style="animation-delay:{k * T / 3:.2f}s"'
        # The question, typed out.
        q = f"Tell me about {asked}"
        tw = text_width(q, fs)
        pad = 13 if m else 16
        qx = W - (14 if m else 40) - tw - 2 * pad
        defs.append(f'<clipPath id="q{k}"><rect class="type" x="{n(qx + pad - 2)}" y="28" width="{n(tw + 6)}" height="38" style="transform-origin:{n(qx + pad - 2)}px 0;animation-delay:{k * T / 3:.2f}s"/></clipPath>')
        art.append(f'<g class="user k{k}" {d}>{thread(TURMERIC, weave(slab(qx, 27, tw + 2 * pad, 40), 27, 67, 5, 0.6), 4)}<g clip-path="url(#q{k})">{text(q, qx + pad, 54, fs, PLUM_D)}</g></g>')
        # Thinking.
        dx, dy = bx, by
        art.append(f'<g class="think" {d}>{thread(IVORY, weave(slab(dx, dy, 82, 40), dy, dy + 40, 6, 0.6), 4)}'
                   + "".join(f'<circle class="dot3" style="animation-delay:{i * 0.16:.2f}s" cx="{dx + 23 + i * 18}" cy="{dy + 21}" r="5" fill="{MADDER}"/>' for i in range(3)) + "</g>")
        # The answer.
        defs.append(f'<clipPath id="p{k}"><rect class="pic" x="{px}" y="{py}" width="{pw}" height="{PIC}" style="transform-origin:0 {py}px;animation-delay:{k * T / 3:.2f}s"/></clipPath>')
        tx = bx + 18 if m else px + pw + 24
        ty = py + PIC + 35 if m else by + 45
        lines = text(name, tx, ty, 28 if m else 30, INDIGO_D)
        more = text(place, tx, ty + (27 if m else 30), fs, MADDER)
        last = "".join(text(s, tx, ty + (55 if m else 65) + i * 26, fs, INDIGO_D) for i, s in enumerate(fact))
        sx, sy = bx + bw - 34, (ty - 9 if m else by + bh - 24)
        horn = (f'<path fill="{MADDER}" d="M{sx - 14} {sy - 4}h6l8-7v22l-8-7h-6z"/><path class="arc" stroke="{MADDER}" stroke-width="2.6" stroke-linecap="round" d="M{sx + 5} {sy - 5}q4 5 0 10"/>'
                f'<path class="arc a2" stroke="{MADDER}" stroke-width="2.6" stroke-linecap="round" d="M{sx + 10} {sy - 9}q8 9 0 18"/>')
        art.append(f'<g class="bot k{k}" {d}>{thread(IVORY, weave(slab(bx, by, bw, bh), by, by + bh, 7, 0.6), 4)}'
                   f'<g clip-path="url(#p{k})"><g transform="translate({px} {py})">{draw(pw)}</g></g>'
                   f'<g class="l1" {d}>{lines}</g><g class="l2" {d}>{more}</g><g class="l3" {d}>{last}{horn}</g></g>')
    # The box where the next question goes.
    iy, ix, iw = by + bh + 12, bx, (bw if m else W - bx - 40)
    art.append(thread(PLUM_D, weave(slab(ix, iy, iw, 36), iy, iy + 36, 8, 0.6), 4) + f'<path stroke="{TURMERIC}" stroke-width="2.5" d="M{ix + 10} {iy + 35}H{ix + iw - 10}"/>'
               + text("Ask about India's heritage", ix + 18, iy + 25, 19, "#CDAFCB") + f'<path class="caret" stroke="{TURMERIC}" stroke-width="2.5" d="M{ix + 12} {iy + 9}v18"/>')
    mx = ix + iw - 62
    art.append(f'<path stroke="{IVORY}" stroke-width="7" stroke-linecap="round" d="M{mx} {iy + 11}v7"/><path stroke="{IVORY}" stroke-width="2.4" stroke-linecap="round" d="M{mx - 8} {iy + 17}q0 8 8 8t8-8M{mx} {iy + 25}v4"/>'
               f'<path fill="{TURMERIC}" d="M{mx + 26} {iy + 8}l22 10-22 10 5-10z"/>')
    on, off = "opacity:1", "opacity:0"
    css = (
        frames("user", [(0, f"{off};transform:translateY(10px)"), (1.2, f"{on};transform:none"), (31.6, f"{on};transform:none"), (32.8, f"{off};transform:none"), (100, f"{off};transform:none")])
        + frames("type", [(0, "transform:scaleX(0)"), (1.4, "transform:scaleX(0)"), (7, "transform:scaleX(1)"), (100, "transform:scaleX(1)")])
        + frames("think", [(0, off), (7.8, off), (8.2, on), (11.6, on), (12, off), (100, off)])
        + frames("bot", [(0, off), (11.8, off), (12.4, on), (31.6, on), (32.8, off), (100, off)])
        + frames("pic", [(0, "transform:scaleY(0)"), (12.4, "transform:scaleY(0);animation-timing-function:steps(25)"), (18.5, "transform:scaleY(1)"), (100, "transform:scaleY(1)")])
        + "".join(frames(f"l{i + 1}", [(0, off), (t, off), (t + 1.4, on), (100, on)]) for i, t in enumerate((14, 15.6, 17.2)))
        + f".user,.type,.think,.bot,.pic,.l1,.l2,.l3{{animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:linear;animation-fill-mode:both}}"
        + "".join(f".{c}{{animation-name:{c}}}" for c in ("user", "type", "think", "bot", "pic", "l1", "l2", "l3"))
        + ".think,.k1,.k2{opacity:0}"
        "@keyframes dot3{0%,60%,100%{transform:none}30%{transform:translateY(-6px)}}.dot3{animation:dot3 .9s ease-in-out infinite}"
        "@keyframes blink{0%,92%,100%{transform:none}96%{transform:scaleY(.1)}}.blink{animation:blink 4s infinite}"
        "@keyframes caret{0%,49%{opacity:1}50%,100%{opacity:0}}.caret{animation:caret 1.1s infinite}"
        "@keyframes arc{0%,100%{opacity:.15}40%{opacity:1}}.arc{animation:arc 1.2s infinite}.a2{animation-delay:.2s}"
        "@keyframes wheel{to{transform:rotate(360deg)}}.wheel{animation:wheel 26s linear infinite}"
        "@keyframes flag{0%,100%{transform:none}50%{transform:skewY(10deg) scaleX(.86)}}.flag{animation:flag 1.3s ease-in-out infinite}"
        "@keyframes glint{0%,100%{transform:none}50%{transform:translateX(7px)}}.glint{animation:glint 3s ease-in-out infinite}"
    )
    frame("historiai", m, "A chat with HistoriAI. Someone asks about the Taj Mahal, the Somnath Temple and the Konark Sun Temple, and each answer arrives with a woven picture of the site.",
          PLUM, (TURMERIC, MADDER), "".join(art), css, "".join(defs), h=H)


# Experience -----------------------------------------------------------------
SKIN, SKIN_D = "#C98A5B", "#A56A40"


def corners(x, y, w, h, a=10):
    return (f"M{n(x)} {n(y + a)}v-{a}h{a}M{n(x + w - a)} {n(y)}h{a}v{a}"
            f"M{n(x + w)} {n(y + h - a)}v{a}h-{a}M{n(x + a)} {n(y + h)}h-{a}v-{a}")


def shown(name, a, b, fade=1.2):
    """Visible between a% and b% of the loop."""
    return frames(name, [(0, "opacity:0"), (a, "opacity:0"), (a + fade, "opacity:1"), (b - fade, "opacity:1"), (b, "opacity:0"), (100, "opacity:0")])


# Recruitronix: the interviewer asks, hears the answer, and notices a glance away.
def recruitronix(m):
    W, H, T = size(m), 240, 13
    TEAL, TEAL_D = "#12616B", "#0C454D"
    py, ph = 28, 152
    ax, aw = (14, 116) if m else (40, 176)
    bw = 184 if m else 268
    bx = W - bw - (14 if m else 40)
    art = [thread(TEAL_D, weave(many([rhomb((i + 0.5) * 47, 104, 22, 60) for i in range(int(W / 47) + 1)]), 14, H - 14, 3))]
    for x, w in ((ax, aw), (bx, bw)):
        art.append(rect(x, py, w, ph, INDIGO_D) + f'<path stroke="{IVORY}" stroke-opacity=".55" stroke-width="3" d="M{x} {py}h{w}v{ph}h-{w}z"/>')
    # Interviewer: a woven diamond with a voice.
    c, cy = ax + aw / 2, py + ph / 2
    hw = 50 if m else 64
    for f, col, k in ((rhomb(c, cy, hw, 66), TURMERIC, 1), (rhomb(c, cy, hw * 0.82, 54), MADDER, 2), (rhomb(c, cy, hw * 0.68, 45), IVORY, 3)):
        art.append(thread(col, weave(f, py, py + ph, k, 1)))
    art.append(f'<g class="blink" style="transform-origin:{c}px {cy - 5}px">{rect(c - 15, cy - 11, 9, 12, INDIGO_D)}{rect(c + 6, cy - 11, 9, 12, INDIGO_D)}</g>')
    art.append('<g class="ask">' + "".join(f'<path class="eq" style="transform-origin:{n(c)}px {cy + 15}px;animation-delay:{-i * 0.17:.2f}s" stroke="{MADDER}" stroke-width="4" d="M{n(c - 12 + i * 6)} {cy + 8}v14"/>' for i in range(5)) + "</g>")
    art.append(f'<path class="hush" stroke="{MADDER}" stroke-width="4" d="M{n(c - 13)} {cy + 15}h26"/>')
    # Candidate.
    d, hy = bx + bw * (0.42 if m else 0.45), py + 66
    bust = many([oval(d, py + ph + 14, 74 if not m else 66, 52)])
    inner = lambda f: clipped(f, box(bx + 2, py + 2, bw - 4, ph - 2))
    art.append(thread(CORAL, weave(inner(bust), py, py + ph, 4, 1)))
    art.append(thread(SKIN_D, weave(box(d - 13, hy + 28, 26, 28), py, py + ph, 5, 0.8)))
    hair = many([lambda y: oval(d, hy - 8, 41, 46)(y) if y < hy + 2 else []])
    art.append(thread("#2B1720", weave(hair, py, py + ph, 6, 1.2)))
    art.append(thread(SKIN, weave(many([oval(d - 36, hy + 6, 7, 10), oval(d + 36, hy + 6, 7, 10)]), py, py + ph, 7, 0.4)))
    art.append(thread(SKIN, weave(lambda y: oval(d, hy + 2, 34, 41)(y) if y > hy - 22 else [], py, py + ph, 8, 0.6)))
    art.append(thread("#2B1720", f"M{n(d - 23)} {hy - 12}h15M{n(d + 8)} {hy - 12}h15"))
    for s in (-15, 15):
        art.append(f'<ellipse cx="{n(d + s)}" cy="{hy}" rx="9" ry="6" fill="#fff"/><g class="look"><circle cx="{n(d + s)}" cy="{hy}" r="4.4" fill="#2B1720"/></g>')
    art.append(f'<path stroke="{SKIN_D}" stroke-width="3" d="M{n(d)} {hy + 5}v10h-4"/>')
    art.append(f'<g class="lips" style="transform-origin:{n(d)}px {hy + 25}px"><ellipse cx="{n(d)}" cy="{hy + 25}" rx="11" ry="6.5" fill="#7A1F2B"/><path stroke="#fff" stroke-width="2.4" d="M{n(d - 6)} {hy + 21.6}h12"/></g>')
    # Trackers: pupils always, lips while speaking, a warning on a glance away.
    art.append(f'<g class="calm"><path stroke="{WATER}" stroke-width="4" d="{corners(d - 54, hy - 20, 108, 36, 11)}"/></g>')
    art.append(f'<g class="say2"><path stroke="{TURMERIC}" stroke-width="4" d="{corners(d - 25, hy + 11, 50, 28, 8)}"/>'
               + "".join(f'<circle cx="{n(d + x)}" cy="{n(hy + 25 + y)}" r="2.4" fill="{IVORY}"/>' for x, y in ((-12, 0), (12, 0), (-5, -7), (5, -7), (0, 8))) + "</g>")
    px = bx + bw - (34 if m else 46)
    phone = f'<path fill="#0B0F24" stroke="{IVORY}" stroke-width="2.5" d="M{px - 12} {py + 84}h24v44h-24z"/>' + rect(px - 8, py + 89, 16, 29, WATER)
    art.append(f'<g class="phone">{phone}</g>')
    art.append(f'<g class="alert"><path stroke="{CORAL}" stroke-width="5" d="{corners(d - 54, hy - 20, 108, 36, 13)}{corners(px - 21, py + 76, 42, 60, 9)}"/>'
               f'<path stroke="{CORAL}" stroke-width="5" d="M{bx} {py}h{bw}v{ph}h-{bw}z"/></g>')
    # Speech between the two, and the transcript under it.
    x0, x1 = ax + aw + 14, bx - 14
    count = int((x1 - x0) / 11)
    gap = (x1 - x0) / count
    rng = random.Random(4)
    tall = [rng.uniform(8, 26) for _ in range(count)]
    for cls, col, sign in (("qw", TURMERIC, 1), ("aw", CORAL, -1)):
        art.append(f'<g class="{cls}">' + "".join(
            f'<path class="eq" style="transform-origin:{n(x0 + (i + 0.5) * gap)}px 76px;animation-delay:{n(sign * i * 0.09 - 5)}s" stroke="{col}" stroke-width="5" stroke-linecap="round" d="M{n(x0 + (i + 0.5) * gap)} {n(76 - t)}v{n(2 * t)}"/>'
            for i, t in enumerate(tall)) + "</g>")
    for i, share in enumerate((1, 0.86, 0.6)):
        y = 126 + i * 15
        art.append(f'<path class="tr t{i}" pathLength="100" stroke-dasharray="100 100" stroke="{IVORY}" stroke-width="5" d="M{x0} {y}h{n((x1 - x0) * share)}"/>')
    says = ["Asks each question out loud", "Transcribes the answer and reads lips", "Flags a glance at another screen"]
    fs = 21 if m else 24
    for i, s in enumerate(says):
        art.append(f'<g class="c{i}">{text(s, W / 2, 212, fs, IVORY, "middle")}</g>')
    q, a, g = (2, 32), (34, 64), (67, 93)
    css = (
        shown("q", *q) + shown("a", *a) + shown("g", *g) + shown("hush", 0, 0.1)
        + frames("nq", [(0, "opacity:1"), (q[0], "opacity:1"), (q[0] + 1, "opacity:0"), (q[1] - 1, "opacity:0"), (q[1], "opacity:1"), (100, "opacity:1")])
        + frames("ng", [(0, "opacity:1"), (g[0] + 2, "opacity:1"), (g[0] + 3, "opacity:0"), (g[1] - 1, "opacity:0"), (g[1], "opacity:1"), (100, "opacity:1")])
        + frames("ga", [(0, "opacity:0"), (g[0] + 2, "opacity:0"), (g[0] + 3, "opacity:1"), (g[0] + 7, "opacity:.35"), (g[0] + 11, "opacity:1"), (g[1] - 1, "opacity:1"), (g[1], "opacity:0"), (100, "opacity:0")])
        + frames("look", [(0, "transform:none"), (g[0], "transform:none"), (g[0] + 2, "transform:translate(4px,2px)"), (g[1] - 3, "transform:translate(4px,2px)"), (g[1] - 1, "transform:none"), (100, "transform:none")])
        + frames("ph", [(0, "transform:translateY(90px);opacity:0"), (g[0] - 2, "transform:translateY(90px);opacity:0"), (g[0] + 1, "transform:none;opacity:1"), (g[1] - 3, "transform:none;opacity:1"), (g[1], "transform:translateY(90px);opacity:0"), (100, "transform:translateY(90px);opacity:0")])
        + frames("lips", [(0, "transform:scaleY(.3)"), (a[0], "transform:scaleY(.3)")] + [(a[0] + 2 + k * 2.6, f"transform:scale({(1, 0.8, 1.1)[k % 3]},{(1.1, 0.4, 0.8, 0.35)[k % 4]})") for k in range(10)] + [(a[1], "transform:scaleY(.3)"), (100, "transform:scaleY(.3)")])
    )
    for i in range(3):
        s0 = a[0] + 2 + i * 9
        css += frames(f"t{i}", [(0, "stroke-dashoffset:100"), (s0, "stroke-dashoffset:100"), (s0 + 8.5, "stroke-dashoffset:0"), (96, "stroke-dashoffset:0;opacity:1"), (99, "stroke-dashoffset:0;opacity:0"), (100, "stroke-dashoffset:100;opacity:0")])
        css += f".t{i}{{animation-name:t{i}}}"
    css += (
        "@keyframes eq{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}.eq{animation:eq .9s ease-in-out infinite}"
        "@keyframes blink{0%,92%,100%{transform:none}96%{transform:scaleY(.1)}}.blink{animation:blink 4s infinite}"
        f".ask,.qw,.aw,.say2,.calm,.alert,.look,.phone,.lips,.tr,.c0,.c1,.c2,.hush{{animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:linear}}"
        ".ask,.qw,.alert,.phone,.c0,.c2{opacity:0}.ask,.qw,.c0{animation-name:q}.aw,.say2,.c1{animation-name:a}.c2{animation-name:g}"
        ".hush{animation-name:nq}.calm{animation-name:ng}.alert{animation-name:ga}.look{animation-name:look}.phone{animation-name:ph}.lips{animation-name:lips}"
    )
    frame("recruitronix", m, "Recruitronix interviews a candidate: it asks a question out loud, transcribes the answer while reading lips, then flags the moment their eyes move to a phone.",
          TEAL, (CORAL, INDIGO_D), "".join(art), css, h=H)


# Prodigy: a hand changes gesture and a phone names it; a scanner names the food.
CALORIES = [("Pizza", 285), ("Donuts", 452), ("Samosa", 262)]  # from calorie_dict in the project's notebook


def prodigy(m):
    W, H = size(m), 404 if m else 212
    half = W if m else W / 2
    art = [thread(MADDER_D, weave(many([ring((i + 0.5) * 60, (j + 0.5) * 100, 30, 50, 6) for i in range(int(W / 60) + 1) for j in range(5)]), 12, H - 12, 3))]
    # The hand. Each finger folds from its knuckle.
    hx, ky, T = (128 if m else 128), 112, 9
    fingers = [(-32, 54), (-15, 63), (2, 57), (19, 43)]
    def tip(x, top, w=14):
        return lambda y: [] if y < top else [(x + 3, x + w - 3)] if y < top + 4 else [(x, x + w)]
    hand = [f'<g class="th" style="transform-origin:{hx - 26}px 158px"><g transform="rotate(-48 {hx - 26} 158)">{thread(SKIN, weave(tip(hx - 34, 108, 16), 108, 158, 2, 0.6))}</g></g>']
    for k, (dx, ln) in enumerate(fingers):
        hand.append(f'<g class="f{k}" style="transform-origin:0 {ky + 6}px">{thread(SKIN, weave(tip(hx + dx, ky - ln), ky - ln, ky + 6, 5 + k, 0.5))}'
                    f'{thread(SKIN_D, f"M{hx + dx + 2} {ky - ln * 0.45:.0f}h10", 2.5)}</g>')
    hand.append(thread(SKIN, weave(lambda y: [(hx - 32, hx + 33)] if y < 158 else [(hx - 24, hx + 25)] if y < 168 else [(hx - 18, hx + 19)], ky, 204, 9, 0.6)))
    hand.append(f'<path stroke="{SKIN_D}" stroke-width="3" d="M{hx - 22} 134q20 12 44-4M{hx - 22} 126q-2 16 12 30"/>')
    art.append("".join(hand))
    art.append(f'<path stroke="{TURMERIC}" stroke-width="4" d="{corners(hx - 76, 30, 144, 152, 14)}"/>')
    art.append(f'<path class="scan" stroke="{TURMERIC}" stroke-width="3" stroke-opacity=".8" d="M{hx - 70} 34h132"/>')
    # The phone.
    fx = 262 if m else 254
    pw = 112
    art.append(f'<path class="beam" stroke="{TURMERIC}" stroke-width="4" stroke-dasharray="5 8" d="M{hx + 76} 106H{fx - 8}"/>')
    art.append(f'<rect x="{fx}" y="26" width="{pw}" height="160" rx="13" fill="{INDIGO_D}" stroke="{IVORY}" stroke-width="3"/>' + rect(fx + 9, 42, pw - 18, 126, IVORY)
               + f'<path stroke="{IVORY}" stroke-width="3" stroke-linecap="round" d="M{fx + pw / 2 - 10} 34h20M{fx + pw / 2 - 6} 177h12"/>')
    names = ["Palm", "Index", "L shape", "Fist"]
    css = ""
    for k, s in enumerate(names):
        art.append(f'<g class="n{k}">{thread(LEAF, weave(rhomb(fx + pw / 2, 72, 17, 17), 54, 90, 4, 0.4, 3), 3)}<path stroke="{IVORY}" stroke-width="4" d="M{fx + pw / 2 - 7} 72l5 6 9-11"/>'
                   f'{text(s, fx + pw / 2, 121, 23, INDIGO_D, "middle")}{text("254 ms", fx + pw / 2, 149, 19, MADDER, "middle")}</g>')
        a = k * 25
        lag = 100 * 0.254 / T
        css += frames(f"n{k}", [(0, "opacity:0")] + ([(a + 1 + lag - 0.1, "opacity:0"), (a + 1 + lag, "opacity:1")]) + [(a + 21.5, "opacity:1"), (a + 22, "opacity:0"), (100, "opacity:0")])
        css += f".n{k}{{animation-name:n{k}" + ("" if k == 0 else ";opacity:0") + "}"
    poses = {"f0": (1, 1, 1, 0), "f1": (1, 0, 0, 0), "f2": (1, 0, 0, 0), "f3": (1, 0, 0, 0), "th": (1, 0, 1, 0)}
    for cls, st in poses.items():
        low = "scale(.45)" if cls == "th" else "scaleY(.2)"
        tr = lambda v: "transform:none" if v else f"transform:{low}"
        pts = []
        for k in range(4):
            pts += [(k * 25 + 1, tr(st[k])), (k * 25 + 22, tr(st[k]))]
        css += frames(cls, [(0, tr(st[0]))] + pts + [(100, tr(st[0]))]) + f".{cls}{{animation-name:{cls}}}"
    # Food.
    ox, oy = (0, 192) if m else (half, 0)
    cx, cy = ox + 128, oy + 106
    F = 9
    art.append(f'<path stroke="{TURMERIC}" stroke-width="4" stroke-dasharray="8 7" d="' + (f"M20 {oy + 8}H{W - 20}" if m else f"M{half} 26V186") + '"/>')
    art.append(thread(IVORY, weave(oval(cx, cy, 72, 72), cy - 74, cy + 74, 3, 0.8)) + thread("#E3D3B4", weave(oval(cx, cy, 57, 57), cy - 60, cy + 60, 4, 0.8)))
    def w(f, col, seed=1, row=3, bleed=0.6):
        return thread(col, weave(f, -60, 60, seed, bleed, row), row + 0.1)
    pizza = w(oval(0, 0, 48, 48), "#C77A33") + w(oval(0, 0, 41, 41), "#F5C544") \
        + w(many([oval(x, y, 8, 8) for x, y in ((-20, -16), (12, -24), (22, 6), (-4, 22), (-27, 10), (0, -2))]), "#C5302E") + f'<path stroke="#C77A33" stroke-width="2.5" d="M0-41V41M-36-20L36 20M-36 20L36-20"/>'
    donut = w(hole(oval(0, 0, 47, 47), 14), "#C98A4B") + w(hole(oval(0, 0, 40, 40), 19), "#F27FA5") \
        + "".join(f'<path stroke="{c_}" stroke-width="4" stroke-linecap="round" d="M{x} {y}l{u} {v}"/>' for x, y, u, v, c_ in ((-28, -12, 5, 4, IVORY), (-8, -31, 6, 1, TURMERIC), (18, -24, 4, 5, WATER), (29, 4, 0, 6, IVORY), (14, 26, 6, -3, TURMERIC), (-14, 28, 5, 3, WATER), (-30, 10, 3, 5, TURMERIC)))
    samosa = w(lambda y: [(-(y + 42) * 0.62, (y + 42) * 0.62)] if -42 < y < 30 else [(-40, 40)] if 30 <= y < 36 else [], "#D9943A") \
        + w(lambda y: [(-(y + 34) * 0.12 - 3, (y + 34) * 0.12 + 3)] if -30 < y < 28 else [], "#EDB45C") + f'<path stroke="#A9661F" stroke-width="3" d="M-36 28q6 7 12 0t12 0 12 0 12 0 12 0 12 0"/>'
    tx = ox + (236 if m else 226)
    for k, (dish, (name, cal)) in enumerate(zip((pizza, donut, samosa), CALORIES)):
        art.append(f'<g class="d d{k}" style="transform-origin:{n(cx)}px {n(cy)}px"><g transform="translate({n(cx)} {n(cy)})">{dish}</g></g>')
        art.append(f'<g class="g{k}">{text(name, tx, cy - 6, 33, IVORY)}{text(f"{cal} calories", tx, cy + 26, 23, TURMERIC)}</g>')
        a, b = k * 100 / 3, (k + 1) * 100 / 3
        rest = "transform:scale(.2) rotate(-60deg);opacity:0"
        css += frames(f"d{k}", ([(0, rest)] if k else []) + [(a, rest), (a + 4, "transform:scale(1.06);opacity:1"), (a + 5.5, "transform:none;opacity:1"), (b - 3, "transform:none;opacity:1"), (b, "transform:scale(.2) rotate(60deg);opacity:0"), (100, rest)][: None if k < 2 else -1])
        css += frames(f"g{k}", ([(0, "opacity:0")] if k else []) + [(a, "opacity:0"), (a + 11, "opacity:0"), (a + 13, "opacity:1"), (b - 3, "opacity:1"), (b - 1, "opacity:0"), (100, "opacity:0")])
        css += f".d{k}{{animation-name:d{k}" + (";opacity:0" if k else "") + f"}}.g{k}{{animation-name:g{k}" + (";opacity:0" if k else "") + "}"
    art.append(f'<path stroke="{WATER}" stroke-width="4" d="{corners(cx - 80, cy - 80, 160, 160, 14)}"/>')
    art.append(f'<path class="scan2" stroke="{WATER}" stroke-width="3" stroke-opacity=".9" d="M{n(cx - 74)} {n(cy - 76)}h148"/>')
    css += (
        f".f0,.f1,.f2,.f3,.th,.n0,.n1,.n2,.n3{{animation-duration:{T}s;animation-iteration-count:infinite}}"
        f".d,.g0,.g1,.g2{{animation-duration:{F}s;animation-iteration-count:infinite}}"
        "@keyframes scan{0%,100%{transform:none}50%{transform:translateY(144px)}}.scan{animation:scan 2.25s ease-in-out infinite}"
        "@keyframes scan2{0%{transform:none;opacity:1}28%{transform:translateY(152px);opacity:1}32%,96%{transform:translateY(152px);opacity:0}100%{transform:none;opacity:0}}.scan2{opacity:0;animation:scan2 3s ease-in-out infinite}"
        "@keyframes beam{to{stroke-dashoffset:-13}}.beam{animation:beam .5s linear infinite}"
    )
    frame("prodigy", m, "A hand changes from open palm to pointing to a fist and a phone names each gesture in 254 milliseconds. Beside it, a scanner names pizza, donuts and samosa with their calories.",
          MADDER, (TURMERIC, INDIGO), "".join(art), css, h=H)


# Skills: one weft thread runs through every row of names. ---------------------
SKILLS = [
    (CORAL, ["Python", "JavaScript", "TypeScript", "SQL", "Java", "C/C++"]),
    (TURMERIC, ["React", "Angular", "Tailwind CSS", "HTML", "CSS"]),
    (WATER, ["Node.js", "Express", "FastAPI", "Flask", "REST APIs"]),
    ("#C79BF0", ["PyTorch", "TensorFlow", "LangChain", "RAG", "Hugging Face"]),
    ("#9BD770", ["MongoDB", "PostgreSQL", "MySQL", "Power BI", "Tableau"]),
    (IVORY, ["Docker", "GitHub Actions", "Git", "Linux", "Postman"]),
]


def skills(m):
    W, fs, line = size(m), 22 if m else 27, 41 if m else 52
    pad = 30 if m else 44
    rows = []
    for color, names in SKILLS:
        room, row = W - 2 * pad - 20, []
        for s in names:
            if row and sum(text_width(r, fs) + 34 for r in row) + text_width(s, fs) > room:
                rows.append((color, row))
                row = []
            row.append(s)
        rows.append((color, row))
    B = 28
    H = B * 2 + 22 + line * len(rows)
    art, glow = [rect(0, 0, W, H, INDIGO_D)], []
    faint = many([ring((i + 0.5) * W / (4 if m else 8), B + 10 + (j + 0.5) * 104, W / (8 if m else 16), 52, 6) for i in range(4 if m else 8) for j in range(-1, int(H / 104) + 1)])
    art.append(thread("#212D6A", weave(faint, B, H - B, 6)))
    words = []
    for k, (color, names) in enumerate(rows):
        y = B + 11 + line * (k + 0.5)
        total = sum(text_width(s, fs) for s in names)
        last = k + 1 == len(rows) or rows[k + 1][0] != color
        gap = (W - 2 * pad - total) / (len(names) + 1)
        if len(names) < 3:
            gap = min(gap, 90)
        gap = min(gap, 74)
        x = (W - total - gap * (len(names) - 1)) / 2
        cuts, at = [], 0
        for s in names:
            cuts.append((at, x - 9))
            words.append(text(s, x, y + fs * 0.31, fs, color))
            at = x + text_width(s, fs) + 9
            x += text_width(s, fs) + gap
        cuts.append((at, W))
        d = "".join(f"M{n(a)} {n(y)}H{n(b)}" for a, b in cuts if b > a)
        glow.append(f'<clipPath id="k{k}"><path d="{"".join(f"M{n(a)} {n(y - 8)}H{n(b)}v16H{n(a)}z" for a, b in cuts if b > a)}"/></clipPath>')
        art.append(f'<path stroke="{color}" stroke-width="5" stroke-opacity=".5" d="{d}"/><path stroke="#000" stroke-opacity=".3" stroke-width="5" stroke-dasharray="2 4" d="{d}"/>')
        flip = k % 2
        art.append(f'<g clip-path="url(#k{k})"><g{f" transform=\"translate({W} 0) scale(-1 1)\"" if flip else ""}><g class="run" style="animation-delay:{n(-k * 0.9)}s">'
                   f'<path stroke="{color}" stroke-width="6" stroke-linecap="round" d="M-150 {n(y)}h120"/><path fill="{IVORY}" d="M-44 {n(y)}l18-7 18 7-18 7z"/></g></g></g>')
    colors = [TURMERIC, CORAL, WATER]
    art += words + [border(0, W, MADDER, colors, 13, 28, B), border(H - B, W, MADDER, colors, 14, 28, B)]
    css = LIT + f"@keyframes run{{0%{{transform:none}}70%,100%{{transform:translateX({W + 200}px)}}}}.run{{animation:run 5.4s ease-in-out infinite}}"
    label = "Tools I work with: " + ", ".join(s for _, names in SKILLS for s in names)
    svg("skills-mobile" if m else "skills", W, H, label, "".join(art) + rect(0, 0, W, H, "url(#tx)"), css, "".join(glow))


# Woven name tags used as buttons. --------------------------------------------
def tag(name, words, ground, ink):
    fs, h = 22, 48
    w = round(text_width(words, fs) + 62)
    raw = weave(lambda y: [(0, w)], 0, h, 5, 2.4, 3)
    edge = f"M12 7H{w - 12}M12 {h - 7}H{w - 12}"
    body = (
        f'<g transform="translate(3 0)">{thread(ground, raw, 3.2)}'
        f'<path class="stitch" stroke="{ink}" stroke-width="2.4" stroke-dasharray="7 5" d="{edge}"/>'
        + thread(ink, weave(many([rhomb(15, 24, 5, 7), rhomb(w - 15, 24, 5, 7)]), 12, 36, 3, 0.3, 3), 3)
        + text(words, w / 2, 32, fs, ink, "middle") + "</g>"
    )
    svg(f"tag-{name}", w + 6, h, words, body, "@keyframes st{to{stroke-dashoffset:-12}}.stitch{animation:st 1.6s linear infinite}")


if __name__ == "__main__":
    for mobile in (False, True):
        hero(mobile)
        shopsphere(mobile)
        anomaly(mobile)
        sales(mobile)
        historiai(mobile)
        recruitronix(mobile)
        prodigy(mobile)
        skills(mobile)
    tag("linkedin", "LinkedIn", INDIGO, IVORY)
    tag("email", "Email me", MADDER, IVORY)
