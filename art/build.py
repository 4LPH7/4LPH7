#!/usr/bin/env python3
"""Builds the animated art for the 4LPH7 profile README.

Needs Pillow (pip install pillow) to read art/logo.png.
Run:  python3 art/build.py
Writes art/header.svg, art/hive.svg and art/footer.svg.
Everything is drawn from code, so tweak the numbers below and rebuild.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent
RNG = random.Random(4)

BG = "#0b0b0d"
WHITE = "#f4f4f2"
RED = "#ff3b30"
YELLOW = "#ffd60a"
BLUE = "#2f6bff"
DIM = "#2a2a30"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


# ---------------------------------------------------------------- shapes
def logo_mask(w, h=None, threshold=110):
    """Samples art/logo.png (white mark on black) onto a w x h grid.
    Returns the set of lit cells and a coverage map from 0 to 1."""
    from PIL import Image

    im = Image.open(OUT / "logo.png").convert("L")
    im = im.crop(im.point(lambda v: 255 if v > 128 else 0).getbbox())
    if h is None:
        h = round(w * im.size[1] / im.size[0])
    small = im.resize((w, h), Image.BOX)
    cells, cover = set(), {}
    for j in range(h):
        for i in range(w):
            v = small.getpixel((i, j))
            if v > threshold:
                cells.add((i, j))
                cover[(i, j)] = v / 255
    return cells, cover


GLYPHS = {
    "4": ["...##.", "..###.", ".####.", "##.##.", "##.##.", "######", "######", "...##.", "...##."],
    "L": ["##....", "##....", "##....", "##....", "##....", "##....", "##....", "######", "######"],
    "P": ["#####.", "######", "##..##", "##..##", "######", "#####.", "##....", "##....", "##...."],
    "H": ["##..##", "##..##", "##..##", "##..##", "######", "######", "##..##", "##..##", "##..##"],
    "7": ["######", "######", "....##", "...##.", "..##..", "..##..", ".##...", ".##...", ".##..."],
}

TINY = {  # 3x5 font for the small lines
    "A": ["###", "#.#", "###", "#.#", "#.#"], "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": ["###", "#..", "#..", "#..", "###"], "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "##.", "#..", "###"], "G": ["###", "#..", "#.#", "#.#", "###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"], "I": ["###", ".#.", ".#.", ".#.", "###"],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"], "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"], "N": ["##.", "#.#", "#.#", "#.#", "#.#"],
    "O": ["###", "#.#", "#.#", "#.#", "###"], "P": ["###", "#.#", "###", "#..", "#.."],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"], "S": ["###", "#..", "###", "..#", "###"],
    "T": ["###", ".#.", ".#.", ".#.", ".#."], "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "Y": ["#.#", "#.#", "###", ".#.", ".#."], "&": [".#.", "#.#", ".#.", "#.#", ".##"],
    "/": ["..#", "..#", ".#.", "#..", "#.."], ".": ["...", "...", "...", "...", ".#."],
    " ": ["...", "...", "...", "...", "..."],
}


def text_cells(s, font, gap=1):
    cells, x = [], 0
    for ch in s:
        g = font[ch]
        for j, row in enumerate(g):
            for i, c in enumerate(row):
                if c == "#":
                    cells.append((x + i, j))
        x += len(g[0]) + gap
    return cells, x - gap


def path(cells, size, ox=0, oy=0):
    return "".join(f"M{ox + i * size:g} {oy + j * size:g}h{size:g}v{size:g}h-{size:g}z" for i, j in cells)


# ---------------------------------------------------------------- header
def header():
    W, H = 900, 280
    out = []
    css = f"""
    .px{{opacity:0;animation:drop .45s cubic-bezier(.2,.8,.3,1) forwards}}
    @keyframes drop{{from{{opacity:0;transform:translateY(-14px)}}to{{opacity:1;transform:none}}}}
    .fade{{opacity:0;animation:fade .8s ease forwards}}
    @keyframes fade{{to{{opacity:1}}}}
    .tw{{animation:tw ease-in-out infinite alternate}}
    @keyframes tw{{from{{opacity:.08}}to{{opacity:.9}}}}
    .r{{animation:gr 7s steps(1) infinite}} .b{{animation:gb 7s steps(1) infinite}} .y{{animation:gy 7s steps(1) infinite}}
    @keyframes gr{{0%,88%,100%{{transform:translate(-3px,2px)}}90%{{transform:translate(-11px,2px)}}92%{{transform:translate(4px,-3px)}}94%{{transform:translate(-7px,5px)}}}}
    @keyframes gb{{0%,88%,100%{{transform:translate(3px,-1px)}}90%{{transform:translate(10px,-2px)}}92%{{transform:translate(-5px,3px)}}94%{{transform:translate(8px,-4px)}}}}
    @keyframes gy{{0%,88%,100%{{transform:translate(-1px,3px)}}90%{{transform:translate(2px,9px)}}92%{{transform:translate(-4px,-2px)}}94%{{transform:translate(1px,6px)}}}}
    .s1{{animation:s1 7s steps(1) infinite}} .s2{{animation:s2 7s steps(1) infinite}} .s3{{animation:s3 7s steps(1) infinite}}
    @keyframes s1{{0%,89%,96%,100%{{transform:none}}90%{{transform:translateX(14px)}}93%{{transform:translateX(-6px)}}}}
    @keyframes s2{{0%,89%,96%,100%{{transform:none}}91%{{transform:translateX(-18px)}}94%{{transform:translateX(9px)}}}}
    @keyframes s3{{0%,89%,96%,100%{{transform:none}}90%{{transform:translateX(7px)}}92%{{transform:translateX(-12px)}}}}
    .cur{{animation:blink 1.1s steps(1) infinite}}
    @keyframes blink{{50%{{opacity:0}}}}
    .pulse{{animation:pulse 9s ease-out infinite;opacity:0}}
    @keyframes pulse{{0%,62%{{opacity:0}}66%{{opacity:.55}}80%,100%{{opacity:0}}}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}.pulse{{opacity:0!important}}}}
    """
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t" shape-rendering="crispEdges">')
    out.append('<title id="t">4LPH7: pixel art of the 4LPH7 lightning mark beside the name 4LPH7, with red, yellow and blue pixels flying in and merging into white</title>')
    out.append(f"<style>{css}</style>")
    out.append(f'<defs><pattern id="g" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="1" height="1" fill="#fff" opacity=".07"/></pattern>'
               f'<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>')
    out.append(f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#g)"/>')

    # twinkling dust, kept out of the busy areas
    for _ in range(46):
        while True:
            x, y = RNG.randrange(12, W - 12), RNG.randrange(12, H - 12)
            if not (50 < x < 300 and 30 < y < 245) and not (320 < x < 760 and 55 < y < 235):
                break
        s = RNG.choice([2, 2, 3])
        col = RNG.choice([WHITE, WHITE, WHITE, RED, YELLOW, BLUE])
        out.append(f'<rect class="tw" x="{x}" y="{y}" width="{s}" height="{s}" fill="{col}" '
                   f'style="animation-duration:{RNG.uniform(1.4, 4.2):.2f}s;animation-delay:-{RNG.uniform(0, 4):.2f}s"/>')

    # the mark
    mw, mh, ms = 30, 30, 6
    mx, my = 82, 50
    cells, _ = logo_mask(mw, mh)
    cells = sorted(cells)
    mark = path(cells, ms)
    out.append(f'<g class="fade" style="animation-delay:.2s">')
    out.append(f'<g transform="translate({mx} {my})">')
    for cls, col in (("y", YELLOW), ("r", RED), ("b", BLUE)):
        out.append(f'<path class="{cls}" d="{mark}" fill="{col}" style="mix-blend-mode:screen" opacity=".9"/>')
    # white mark sliced into three bands that jump during a glitch
    band = mh * ms / 3
    out.append("<defs>" + "".join(
        f'<clipPath id="k{i}"><rect x="-40" y="{i * band:g}" width="{mw * ms + 80}" height="{band + .5:g}"/></clipPath>'
        for i in range(3)) + "</defs>")
    for i in range(3):
        out.append(f'<g clip-path="url(#k{i})"><path class="s{i + 1}" d="{mark}" fill="{WHITE}"/></g>')
    # flash when the three agents arrive
    out.append(f'<path class="pulse" d="{mark}" fill="#fff" style="filter:blur(0)"/>')
    out.append("</g></g>")

    # three agents fly in and merge into the mark
    cx, cy = mx + mw * ms / 2, my + mh * ms / 2
    paths = [
        (RED, f"M{cx - 250} {cy - 140} C {cx - 150} {cy + 120}, {cx - 40} {cy - 120}, {cx} {cy}"),
        (YELLOW, f"M{cx + 40} {H + 20} C {cx + 230} {cy + 40}, {cx - 90} {cy + 120}, {cx} {cy}"),
        (BLUE, f"M{cx + 290} {cy - 160} C {cx + 160} {cy - 60}, {cx + 120} {cy + 90}, {cx} {cy}"),
    ]
    for col, d in paths:
        out.append(f'<g opacity="0"><rect x="-4" y="-4" width="8" height="8" fill="{col}"/>'
                   f'<rect x="-9" y="-1" width="4" height="2" fill="{col}" opacity=".5"/>'
                   f'<animateMotion dur="9s" repeatCount="indefinite" path="{d}" keyPoints="0;0;1;1" keyTimes="0;.18;.65;1" calcMode="spline" keySplines="0 0 1 1;.5 0 .3 1;0 0 1 1"/>'
                   f'<animate attributeName="opacity" dur="9s" repeatCount="indefinite" values="0;0;1;1;0;0" keyTimes="0;.17;.2;.63;.66;1"/></g>')

    # wordmark, assembled pixel by pixel
    ws = 11
    wx, wy = 340, 58
    wcells, wcols = text_cells("4LPH7", GLYPHS, gap=1)
    wpath = path(wcells, ws, wx, wy)
    out.append(f'<g class="fade" style="animation-delay:1.5s">')
    for cls, col in (("y", YELLOW), ("r", RED), ("b", BLUE)):
        out.append(f'<path class="{cls}" d="{wpath}" fill="{col}" opacity=".85" style="mix-blend-mode:screen"/>')
    out.append("</g>")
    order = list(wcells)
    RNG.shuffle(order)
    for n, (i, j) in enumerate(order):
        out.append(f'<rect class="px" x="{wx + i * ws}" y="{wy + j * ws}" width="{ws}" height="{ws}" fill="{WHITE}" '
                   f'style="animation-delay:{.3 + n * 1.1 / len(order):.2f}s"/>')
    out.append(f'<path class="fade" style="animation-delay:1.45s" d="{wpath}" fill="{WHITE}"/>')
    cur_x = wx + (wcols + 1) * ws
    out.append(f'<rect class="cur" x="{cur_x}" y="{wy + 6 * ws}" width="{ws * 2}" height="{ws * 3}" fill="{WHITE}"/>')

    # small line underneath
    ts = 4
    tcells, tcols = text_cells("PYTHON AND AI ENGINEER", TINY)
    out.append(f'<path class="fade" style="animation-delay:1.9s" d="{path(tcells, ts, wx, 192)}" fill="#9a9aa2"/>')
    t2, _ = text_cells("AGENTS / MCP / ML", TINY)
    out.append(f'<path class="fade" style="animation-delay:2.2s" d="{path(t2, ts, wx, 222)}" fill="#5c5c66"/>')

    out.append("</g></svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- hive (ascii)
RAMP = "+*x#%@"


def hive():
    W, H = 900, 430
    cols, rows = 42, 22
    fs, lh = 15, 17
    cw = fs * 0.6
    ox, oy = 26, 72
    cells, depth = logo_mask(cols, rows, threshold=90)
    frames = 18
    T = 3.6

    def frame(k):
        lines = []
        pos = -0.4 + 1.8 * k / frames  # light band sweeps top-left to bottom-right
        for j in range(rows):
            row = []
            for i in range(cols):
                if (i, j) not in cells:
                    row.append(" ")
                    continue
                u = (i / cols + j / rows) / 2
                glow = math.exp(-((u - pos) / 0.1) ** 2)
                v = 0.1 + 0.5 * depth[(i, j)] + 0.6 * glow
                row.append(RAMP[max(0, min(len(RAMP) - 1, int(v * len(RAMP))))])
            lines.append("".join(row).rstrip())
        return lines

    # static fringe around the stroke, like the colour split on the avatar
    def fringe():
        red, blue, yel = [], [], []
        for j in range(rows):
            r, b, y = [" "] * cols, [" "] * cols, [" "] * cols
            for i in range(cols):
                if (i, j) in cells:
                    continue
                if (i + 1, j) in cells:
                    r[i] = ":"
                elif (i - 1, j) in cells:
                    b[i] = ":"
                elif (i, j - 1) in cells:
                    y[i] = "."
            red.append("".join(r).rstrip()); blue.append("".join(b).rstrip()); yel.append("".join(y).rstrip())
        return red, blue, yel

    def block(lines, x, y, fill, extra=""):
        t = [f'<text x="{x}" y="{y}" fill="{fill}" {extra}>']
        for j, ln in enumerate(lines):
            t.append(f'<tspan x="{x}" dy="{0 if j == 0 else lh}">{esc(ln)}</tspan>')
        t.append("</text>")
        return "".join(t)

    log = [
        ("claude", RED, "dead end in auth/session.rs", "warning saved for everyone"),
        ("hive", WHITE, "warning fades unless backed up", ""),
        ("codex", YELLOW, "opened auth/session.rs", "warned, went around it"),
        ("antigravity", BLUE, "same fix worked here too", "backed twice"),
        ("hive", WHITE, "lesson promoted", "all three know it now"),
    ]
    LT = 16  # seconds per loop of the log
    END = 92  # % of the loop where every line clears together
    kf = []
    for n in range(len(log)):
        s = (1.0 + n * 2.1) / LT * 100
        kf.append(f"@keyframes l{n}{{0%,{s:.2f}%{{opacity:0}}{s + .01:.2f}%,{END}%{{opacity:1}}{END + .01}%,100%{{opacity:0}}}}"
                  f"@keyframes q{n}{{0%,{s - 2.5:.2f}%{{opacity:0}}{s - 2.49:.2f}%,{s:.2f}%{{opacity:1}}{s + .01:.2f}%,100%{{opacity:0}}}}")
    css = f"""
    text{{font-family:{MONO};font-size:{fs}px;white-space:pre}}
    .f{{opacity:0;animation:f {T}s steps(1) infinite}}
    @keyframes f{{0%{{opacity:1}}{100 / frames:.3f}%{{opacity:0}}100%{{opacity:0}}}}
    {''.join(kf)}
    .cur{{animation:blink 1s steps(1) infinite}}
    @keyframes blink{{50%{{opacity:0}}}}
    @media (prefers-reduced-motion:reduce){{text,rect{{animation:none!important}}.f0,.ln{{opacity:1!important}}.sc{{opacity:0!important}}}}
    """
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">',
           '<title id="t">ASCII art of the 4LPH7 lightning mark with a light sweeping across it, next to a log of three coding agents sharing one memory through Hive_Mind</title>',
           f"<style>{css}</style>",
           f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>',
           f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>',
           f'<rect x="0" y="0" width="{W}" height="40" fill="#121216"/><rect x="0" y="40" width="{W}" height="1" fill="{DIM}"/>',
           f'<text x="24" y="26" fill="#7a7a84">~/hive_mind</text><text x="{W - 24}" y="26" fill="#7a7a84" text-anchor="end">three agents, one memory</text>']
    red, blue, yel = fringe()
    out.append(block(red, ox, oy, RED))
    out.append(block(blue, ox, oy, BLUE))
    out.append(block(yel, ox, oy, YELLOW, 'opacity=".7"'))
    for k in range(frames):
        out.append(block(frame(k), ox, oy, WHITE,
                         f'class="f f{k}" style="animation-delay:{k * T / frames - T:.3f}s"'))

    # log on the right
    lx, ly, step = 418, 112, 54
    out.append(f'<text x="{lx}" y="{ly - 32}" fill="#7a7a84">$ hive watch</text>')
    glyphs = "!<>-_/[]{}=+*^?#01"
    for n, (who, col, msg, res) in enumerate(log):
        y = ly + n * step
        line = f'<tspan fill="{col}">{who:<12}</tspan><tspan fill="#d6d6dc">{esc(msg)}</tspan>'
        sub = f'<tspan x="{lx}" dy="20" fill="#7a7a84">{"" if not res else " " * 12 + "-> " + esc(res)}</tspan>'
        scr = "".join(RNG.choice(glyphs) for _ in range(12 + len(msg)))
        out.append(f'<text class="sc" x="{lx}" y="{y}" fill="#5a5a64" style="opacity:0;animation:q{n} {LT}s steps(1) infinite">{esc(scr)}</text>')
        out.append(f'<text class="ln" x="{lx}" y="{y}" style="opacity:0;animation:l{n} {LT}s steps(1) infinite">{line}{sub}</text>')
    out.append(f'<rect class="cur" x="{lx}" y="{ly + len(log) * step - 16}" width="9" height="17" fill="{WHITE}"/>')
    out.append("</g></svg>")
    return "\n".join(out)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------- footer
def footer():
    W, H = 900, 96
    words = ["BUILD", "BREAK", "LEARN", "REPEAT"]
    ps = 6
    T = 8
    css = f"""
    .w{{opacity:0;animation:w {T}s steps(1) infinite}}
    @keyframes w{{0%{{opacity:1}}25%{{opacity:0}}100%{{opacity:0}}}}
    .brk{{animation:brk {T}s steps(1) infinite}}
    @keyframes brk{{0%,30%,100%{{transform:none}}31%{{transform:translateX(9px)}}33%{{transform:translateX(-5px)}}35%{{transform:translateX(3px)}}37%{{transform:none}}}}
    @media (prefers-reduced-motion:reduce){{.w{{animation:none}}.w0{{opacity:1}}}}
    """
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">',
           '<title id="t">Pixel text cycling through build, break, learn, repeat</title>',
           f"<style>{css}</style>",
           f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>',
           f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>']
    # small mark on the left
    cells, _ = logo_mask(14, 14, threshold=100)
    m = path(sorted(cells), 4, 34, 20)
    out.append(f'<path d="{m}" fill="{RED}" transform="translate(-2 1)" opacity=".9"/><path d="{m}" fill="{BLUE}" transform="translate(2 -1)" opacity=".9"/><path d="{m}" fill="{WHITE}"/>')
    for k, wd in enumerate(words):
        cells, wcols = text_cells(wd, TINY)
        x = (W - wcols * ps) / 2
        p = path(cells, ps, x, (H - 5 * ps) / 2)
        cls = f"w w{k}"
        g = f'<g class="{cls}" style="animation-delay:{k * T / 4 - T:.2f}s">'
        if wd == "BREAK":
            g += (f'<path d="{p}" fill="{RED}" transform="translate(-4 2)" opacity=".85"/>'
                  f'<path d="{p}" fill="{BLUE}" transform="translate(4 -2)" opacity=".85"/>'
                  f'<path class="brk" d="{p}" fill="{WHITE}"/>')
        else:
            g += f'<path d="{p}" fill="{WHITE}"/>'
        out.append(g + "</g>")
    dots = "".join(f'<rect x="{W - 120 + k * 16}" y="{H / 2 - 3}" width="6" height="6" fill="{c}"/>'
                   for k, c in enumerate([RED, YELLOW, BLUE, WHITE]))
    out.append(dots + "</g></svg>")
    return "\n".join(out)


if __name__ == "__main__":
    for name, fn in (("header", header), ("hive", hive), ("footer", footer)):
        RNG.seed(4)
        svg = fn()
        (OUT / f"{name}.svg").write_text(svg)
        print(f"{name}.svg  {len(svg.encode()) / 1024:.1f} KB")
