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


# Project bands --------------------------------------------------------------
BH = 208


def size(mobile):
    return 440 if mobile else 846


def frame(name, mobile, label, ground, edge, art, css="", defs="", top=None):
    """A cloth band: ground, art, then a narrow woven edge at both ends."""
    W = size(mobile)
    strip = ""
    for y in (0, BH - 12):
        if y == 0 and top is not None:
            strip += top
            continue
        count = round(W / 18)
        p, base = W / count, y if y == 0 else y + 12
        teeth = lambda yy: [((i + 0.5) * p - t, (i + 0.5) * p + t) for i in range(count) for t in [p / 2 * (1 - abs(yy - base) / 13)]]
        strip += rect(0, y, W, 12, edge[0]) + thread(edge[1], weave(teeth, y, y + 12, 5, 0.4, 3), 3.1)
    body = f'<g clip-path="url(#cl)">{rect(0, 0, W, BH, ground)}{art}{strip}</g>{rect(0, 0, W, BH, "url(#tx)")}'
    svg(name + ("-mobile" if mobile else ""), W, BH, label, body, css, clip(W, BH) + defs)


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


# Leaderboard: five threads trade places as scores come in.
def leaderboard(m):
    W, T = size(m), 16
    now = W - (150 if m else 200)
    lanes = [36, 70, 104, 138, 172]
    order = [[0, 1, 2, 3, 4], [1, 0, 2, 4, 3], [1, 2, 0, 4, 3], [2, 1, 4, 0, 3], [2, 4, 1, 0, 3], [4, 2, 0, 1, 3], [4, 0, 2, 3, 1], [0, 4, 2, 3, 1], [0, 1, 4, 2, 3]]
    # order[k][lane] = thread; the last hands back to the first.
    K, seg = len(order), 128
    loop = K * seg
    col = [MADDER, WATER, IVORY, LEAF, INDIGO]
    rank = [[o.index(t) for o in order] for t in range(5)]
    ease = lambda u: u * u * (3 - 2 * u)
    def y_at(t, x):
        x %= loop
        k = int(x // seg)
        u = min(1, max(0, (x - k * seg - 34) / (seg - 34)))
        a, b = lanes[rank[t][k]], lanes[rank[t][(k + 1) % K]]
        return a + (b - a) * ease(u)
    art, css = [], frames("run", [(0, "transform:translateX(0)"), (100, f"transform:translateX(-{loop}px)")])
    ropes, heads = [], []
    span = int((loop + now) / 16) + 2
    for t in (4, 3, 2, 1, 0):
        d = "M" + "L".join(f"{j * 16} {n(y_at(t, j * 16))}" for j in range(span))
        ropes.append(f'<path stroke="{TURMERIC}" stroke-width="19" stroke-linejoin="round" d="{d}"/><path stroke="{col[t]}" stroke-width="12" stroke-linejoin="round" d="{d}"/>'
                     f'<path stroke="#000" stroke-opacity=".22" stroke-width="12" stroke-dasharray="2 5" d="{d}"/>')
        steps = 72
        css += frames(f"h{t}", [(100 * j / steps, f"transform:translateY({n(y_at(t, now + loop * j / steps))}px)") for j in range(steps + 1)])
        css += f".h{t}{{transform:translateY({n(y_at(t, now))}px);animation:h{t} {T}s linear infinite}}"
        shape = thread(PLUM_D, weave(rhomb(now, 0, 21, 19), -20, 20, 60 + t, 0.6)) + thread(col[t], weave(rhomb(now, 0, 14, 13), -16, 16, 61 + t, 0.6)) \
            + thread(TURMERIC, weave(rhomb(now, 0, 5, 5), -6, 6, 1, 0))
        heads.append(f'<g class="h{t}">{shape}</g>')
    art.append(f'<g clip-path="url(#past)"><g class="run">{"".join(ropes)}</g></g>' + "".join(heads))
    x = now + (32 if m else 40)
    fs = 22 if m else 25
    br = f"M{x + 4} {lanes[1] - 9}h-7V{lanes[2] + 9}h7M{x + 4} {lanes[3] - 9}h-7V{lanes[4] + 9}h7"
    art.append(f'<path stroke="{PLUM_D}" stroke-width="3" d="{br}"/>')
    art.append(text("Legend", x + 12, lanes[0] + fs * 0.34, fs, PLUM_D) + text("Elite", x + 12, (lanes[1] + lanes[2]) / 2 + fs * 0.34, fs, PLUM_D)
               + text("Top 10", x + 12, (lanes[3] + lanes[4]) / 2 + fs * 0.34, fs, PLUM_D))
    css += f".run{{animation:run {T}s linear infinite}}"
    frame("leaderboard", m, "Five colored threads trade places on a live leaderboard, earning the badges Legend, Elite and Top 10.",
          TURMERIC, (PLUM, CORAL), "".join(art), css, f'<clipPath id="past"><path d="M0 0H{now}V{BH}H0z"/></clipPath>')


# HistoriAI: a question goes down the stepwell and an answer comes back up.
def historiai(m):
    W, T, N = size(m), 9, 7
    pool = 96 if m else 150
    sw = (W - pool) / 2 / N
    y0, rise = 48, 18
    c = W / 2
    tone = ["#F7D9A0", "#F2BE62", "#EB9F3C", "#DE7B36", "#C95638", "#A93A40", "#82294A"]
    art = []
    # Hanging lamps between the walls.
    for i, dx in enumerate((-0.17, 0, 0.17)):
        lx, ly = c + dx * W, 34 if i == 1 else 26
        lamp = thread(TURMERIC, weave(rhomb(lx, ly + 14, 9, 12), ly, ly + 28, 70 + i, 0.5, 3), 3) + thread(IVORY, weave(rhomb(lx, ly + 14, 4, 5), ly, ly + 28, 71 + i, 0.2, 3), 3)
        art.append(f'<g class="lamp" style="transform-origin:{n(lx)}px 10px;animation-delay:{-i * 0.9}s"><path stroke="{TURMERIC}" stroke-width="2" d="M{n(lx)} 10V{ly + 4}"/>{lamp}</g>')
    for i in range(N):
        y = y0 + i * rise
        for side in (0, 1):
            x = i * sw if side == 0 else W - (i + 1) * sw
            art.append(thread(tone[i], weave(lambda yy, x=x: [(x, x + sw + 0.5)], y, BH, 80 + i * 2 + side, 0.7)))
            shade = [rhomb(x + sw / 2, yy, sw * 0.36, 9) for yy in range(y + 18, BH, 24)]
            art.append(f'<g opacity=".28">{thread(PLUM_D, weave(many(shade), y, BH, 90 + i, 1))}</g>')
            art.append(rect(x, y, sw + 0.5, 4, IVORY, ' opacity=".55"'))
    wy = 172
    x0, x1 = N * sw, W - N * sw
    art.append(rect(x0, wy, x1 - x0, 40, "#1C7F86"))
    for i, yy in enumerate((178, 186, 194)):
        dash = "".join(f"M{n(x)} {yy}h14" for x in range(int(x0) - 30 + i * 9, int(x1) + 30, 26))
        art.append(f'<g clip-path="url(#pool)"><path class="wave" style="animation-delay:{-i * 0.7}s" stroke="#7FE0D6" stroke-width="3" d="{dash}"/></g>')
    # Ripples.
    for k in range(2):
        art.append(f'<g clip-path="url(#pool)"><ellipse class="rip r{k}" cx="{n(c)}" cy="{wy + 8}" rx="60" ry="13" stroke="{IVORY}" stroke-width="3"/></g>')
    # Passages found in the water.
    for k, dx in enumerate((-32, 0, 32)):
        art.append(f'<g class="find f{k}"><g transform="translate({n(c + dx * (0.8 if m else 1.2))} {wy + 6})">{thread(WATER, weave(rhomb(0, 0, 10, 12), -12, 12, 5 + k, 0.4, 3), 3)}{thread(IVORY, weave(rhomb(0, 0, 4, 5), -6, 6, 5, 0.2, 3), 3)}</g></g>')
    # The question and the answer.
    def token(cls, fill, mark, ink):
        g = thread(PLUM_D, weave(rhomb(0, 0, 25, 25), -26, 26, 3, 0.5, 3), 3) + thread(fill, weave(rhomb(0, 0, 21, 21), -22, 22, 4, 0.5, 3), 3)
        return f'<g class="{cls}">{g}{mark(ink)}</g>'
    art.append(token("ask", IVORY, lambda k: text("?", 0, 9, 27, k, "middle"), MADDER))
    art.append(token("tell", TURMERIC, lambda k: f'<path stroke="{k}" stroke-width="3.4" stroke-linecap="round" d="M-8-5H8M-10 1H10M-7 7H5"/>', PLUM_D))
    # Hop down for 38% of the loop, up again for the last 38%.
    def hops(start, end, pts):
        out, k = [], len(pts) - 1
        for i in range(k):
            a, b = pts[i], pts[i + 1]
            t0, t1 = start + (end - start) * i / k, start + (end - start) * (i + 1) / k
            out.append((t0, f"opacity:1;transform:translate({n(a[0])}px,{n(a[1])}px);animation-timing-function:cubic-bezier(.3,.5,.6,1)"))
            out.append((t0 + (t1 - t0) * 0.5, f"opacity:1;transform:translate({n((a[0] + b[0]) / 2)}px,{n(min(a[1], b[1]) - 13)}px);animation-timing-function:cubic-bezier(.5,0,.8,.5)"))
        out.append((end, f"opacity:1;transform:translate({n(pts[-1][0])}px,{n(pts[-1][1])}px)"))
        return out
    down = [((i + 0.5) * sw, y0 + i * rise - 21) for i in range(N)]
    up = [(W - x, y) for x, y in reversed(down)]
    ask = [(0, f"opacity:0;transform:translate(-30px,{y0 - 40}px)")] + hops(3, 34, down) + [(38, f"opacity:1;transform:translate({n(c)}px,{wy - 12}px)"), (41, f"opacity:0;transform:translate({n(c)}px,{wy + 26}px)"), (100, f"opacity:0;transform:translate({n(c)}px,{wy + 26}px)")]
    tell = [(0, f"opacity:0;transform:translate({n(c)}px,{wy - 40}px) scale(.4)"), (57, f"opacity:0;transform:translate({n(c)}px,{wy - 44}px) scale(.4)"), (60, f"opacity:1;transform:translate({n(c)}px,{wy - 48}px)"), (64, f"opacity:1;transform:translate({n(c)}px,{wy - 48}px)")] \
        + hops(67, 97, up) + [(100, f"opacity:0;transform:translate({W + 30}px,{y0 - 40}px)")]
    css = frames("ask", ask) + frames("tell", tell)
    css += frames("rip", [(0, "opacity:0;transform:scale(.1)"), (39, "opacity:0;transform:scale(.1)"), (41, "opacity:1"), (55, "opacity:0;transform:scale(1.3)"), (100, "opacity:0;transform:scale(1.3)")])
    for k, dx in enumerate((32, 0, -32)):
        gx = dx * (0.8 if m else 1.2)
        css += frames(f"f{k}", [(0, "opacity:0"), (43 + k * 1.5, "opacity:0;transform:none"), (47 + k * 1.5, f"opacity:1;transform:translateY(-30px)"),
                                (54, "opacity:1;transform:translateY(-34px)"), (59, f"opacity:0;transform:translate({n(gx)}px,-54px)"), (100, f"opacity:0;transform:translate({n(gx)}px,-54px)")])
        css += f".f{k}{{animation-name:f{k}}}"
    css += (
        f".ask,.tell,.find,.rip{{animation-duration:{T}s;animation-iteration-count:infinite}}.find,.rip{{opacity:0}}"
        f".ask{{transform:translate({n(down[2][0])}px,{n(down[2][1])}px);animation-name:ask}}.tell{{transform:translate({n(up[4][0])}px,{n(up[4][1])}px);animation-name:tell}}"
        f".rip{{transform-origin:{n(c)}px {wy + 8}px;animation-name:rip}}.r1{{animation-delay:.25s}}"
        "@keyframes wave{to{transform:translateX(26px)}}.wave{animation:wave 2.4s linear infinite}"
        "@keyframes lamp{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(7deg)}}.lamp{animation:lamp 3.6s ease-in-out infinite}"
    )
    frame("historiai", m, "A question hops down the steps of an Indian stepwell into the water, gathers three passages, and climbs back out as an answer.",
          PLUM, (TURMERIC, MADDER), "".join(art), css, f'<clipPath id="pool"><rect x="{n(x0)}" y="{wy}" width="{n(x1 - x0)}" height="36"/></clipPath>')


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
        leaderboard(mobile)
        historiai(mobile)
        skills(mobile)
    tag("linkedin", "LinkedIn", INDIGO, IVORY)
    tag("email", "Email me", MADDER, IVORY)
