"""Build the README's static SVG cards: hero (dot-matrix greeting + typing
line), about card and project cards. Run: python .github/scripts/make_assets.py
Writes into assets/. Same palette as stats_card.py and the banner."""
import os, textwrap
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets")
INK, MUTE, BG, RED, LINE = "#f0f0ec", "#8a8a86", "#0c0c0c", "#d71921", "#1e1e1e"
FONT = "'JetBrains Mono','Cascadia Mono','SFMono-Regular',Consolas,monospace"

G = {  # 5x7 dot font (rows top to bottom); punctuation may be narrower
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ",": ["..", "..", "..", "..", "..", ".#", "#."],
    "'": ["#", "#", ".", ".", ".", ".", "."],
    ":": [".", ".", "#", ".", ".", "#", "."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "!": ["#", "#", "#", "#", "#", ".", "#"],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "-": ["....", "....", "....", "####", "....", "....", "...."],
}

def dots(text):
    """(col, row) dots for text, plus width in columns."""
    out, x = [], 0
    for ch in text.upper():
        g = G.get(ch, G[" "])
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "#":
                    out.append((x + c, r))
        x += len(g[0]) + 1
    return out, x - 1

def dot_text(text, x0, y0, pitch, r, fill, anchor="start"):
    pts, w = dots(text)
    if anchor == "middle":
        x0 -= w * pitch / 2
    return "".join(f'<circle cx="{x0 + c * pitch:.1f}" cy="{y0 + rr * pitch:.1f}" r="{r}" fill="{fill}"/>'
                   for c, rr in pts), w * pitch

def svg(w, h, body, extra_style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>.h{{font:600 12px {FONT};fill:{MUTE};letter-spacing:2px}}'
            f'.t{{font:500 14px {FONT};fill:{MUTE}}}.v{{font:500 14px {FONT};fill:{INK}}}{extra_style}</style>'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{BG}" stroke="{LINE}"/>{body}</svg>')

# ---- hero: greeting + typing lines ----------------------------------------
def hero():
    W, H = 880, 230
    greet, _ = dot_text("YOOO, I'M DITIK", W / 2, 46, 9, 3.6, INK, "middle")
    lines = ["I BUILD STUFF FOR FUN. THAT'S IT.", "WANT IT TO EXIST? I MAKE IT.",
             "PYTHON, DATA & SIMULATIONS.", "USUALLY CODING AT 2AM.", "BASED IN NEPAL."]
    type_s, hold_s, erase_s = 1.8, 1.6, 0.6
    slot = type_s + hold_s + erase_s
    T = slot * len(lines)
    pct = lambda t: f"{100 * t / T:.3f}%"
    pitch, y0 = 4.4, 152
    css, body = [], [greet]
    for i, ln in enumerate(lines):
        pts, wcols = dots(ln)
        lw = wcols * pitch
        x0 = (W - lw) / 2
        n = len(ln)
        s0 = i * slot
        circles = "".join(f'<circle cx="{x0 + c * pitch:.1f}" cy="{y0 + r * pitch:.1f}" r="2.0" fill="{RED}"/>'
                          for c, r in pts)
        # a background-coloured cover slides right (typing) and back (erasing)
        cover = (f'<g class="c{i}"><rect x="{x0 - 3}" y="{y0 - 4}" width="{lw + 20}" height="{7 * pitch + 8}" fill="{BG}"/>'
                 f'<rect class="k" x="{x0 - 2}" y="{y0 - 3}" width="6" height="{7 * pitch + 2}" fill="{INK}"/></g>')
        body.append(f'<g class="l{i}">{circles}{cover}</g>')
        vis = [f"0%{{opacity:0}}"] if s0 > 0 else []
        vis += [f"{pct(s0)}{{opacity:1}}", f"{pct(s0 + slot - 0.001)}{{opacity:1}}", f"{pct(s0 + slot)}{{opacity:0}}", "100%{opacity:0}"]
        css.append(f"@keyframes v{i}{{{''.join(vis)}}}.l{i}{{opacity:0;animation:v{i} {T}s step-end infinite}}")
        mv = [f"0%{{transform:translateX(0)}}",
              f"{pct(s0)}{{transform:translateX(0);animation-timing-function:steps({n},end)}}",
              f"{pct(s0 + type_s)}{{transform:translateX({lw + 6:.1f}px)}}",
              f"{pct(s0 + type_s + hold_s)}{{transform:translateX({lw + 6:.1f}px);animation-timing-function:steps({n},end)}}",
              f"{pct(s0 + slot)}{{transform:translateX(0)}}", "100%{transform:translateX(0)}"]
        css.append(f"@keyframes m{i}{{{''.join(mv)}}}.c{i}{{animation:m{i} {T}s linear infinite}}")
    css.append("@keyframes b{0%,49%{opacity:1}50%,100%{opacity:0}}.k{animation:b .8s step-end infinite}")
    clip = f'<clipPath id="cl"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath>'
    return svg(W, H, clip + '<g clip-path="url(#cl)">' + "".join(body) + "</g>", "".join(css))

# ---- about card ------------------------------------------------------------
def about():
    W, PAD = 880, 44
    intro = ("I don't wait for the perfect app to show up. If I want something to exist, I just make it. "
             "A music player with no ads? Built it. A home screen that looks the way I want? Built it. "
             "These days that itch looks like Python crunching numbers: pulling messy real-world data, "
             "cleaning it up, and throwing thousands of simulations at it to see what actually holds up. "
             "Half science, half curiosity, all for fun.")
    rows = [("BASED IN", "Nepal"),
            ("INTO", "data analysis + Monte Carlo simulations"),
            ("STACK", "Python, NumPy, pandas, SciPy"),
            ("LIKES", "probability, modelling, checking numbers against reality"),
            ("WEB", "FastAPI backends, React + TypeScript front ends"),
            ("ON THE SIDE", "desktop + Android apps (Kotlin, C#/.NET)"),
            ("OPEN TO", "collabs on anything that sounds fun")]
    b = [f'<text x="{PAD}" y="48" class="h">ABOUT</text>',
         f'<circle cx="{W - PAD - 5}" cy="44" r="5" fill="{RED}"/>']
    y = 84
    for ln in textwrap.wrap(intro, 96):
        b.append(f'<text x="{PAD}" y="{y}" class="t">{escape(ln)}</text>')
        y += 22
    y += 18
    b.append(f'<line x1="{PAD}" y1="{y - 14}" x2="{W - PAD}" y2="{y - 14}" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="2 6" stroke-linecap="round"/>')
    y += 14
    for k, v in rows:
        b.append(f'<text x="{PAD}" y="{y}" class="h">{k}</text><text x="{PAD + 160}" y="{y}" class="v">{escape(v)}</text>')
        y += 30
    return svg(W, y + 10, "".join(b))

# ---- project cards -----------------------------------------------------------
PROJECTS = [
    ("tune", "TUNE", "Ad-free YouTube Music player for Windows + Android. Light on battery, your own colours.", "C# / KOTLIN"),
    ("quiet-home", "QUIET HOME", "A dot-matrix home screen for Nothing phones. Black tiles, dotted icons, no root needed.", "KOTLIN"),
    ("thumbnail", "THUMBNAILS", "Thumbnail maker for Nepali newsrooms. Pick a brand, drop a photo, type a headline, done.", "WEB"),
    ("nike", "NIKE SHOP", "Flutter e-commerce app mock-up. Where the Flutter era began.", "FLUTTER"),
]

def project(name, desc, tag):
    W, H, PAD = 432, 200, 28
    title, _ = dot_text(name, PAD, 34, 5, 2.1, INK)
    b = [title, f'<circle cx="{W - PAD - 5}" cy="42" r="5" fill="{RED}"/>']
    y = 104
    for ln in textwrap.wrap(desc, 44):
        b.append(f'<text x="{PAD}" y="{y}" class="t">{escape(ln)}</text>')
        y += 22
    b.append(f'<text x="{PAD}" y="{H - 26}" class="h">{tag}</text>')
    b.append(f'<text x="{W - PAD}" y="{H - 26}" class="h" text-anchor="end">VIEW REPO -&gt;</text>')
    return svg(W, H, "".join(b))

os.makedirs(OUT, exist_ok=True)
files = {"hero.svg": hero(), "about.svg": about()}
for slug, name, desc, tag in PROJECTS:
    files[f"project-{slug}.svg"] = project(name, desc, tag)
for f, s in files.items():
    open(os.path.join(OUT, f), "w", encoding="utf-8").write(s)
    print(f, len(s) // 1024, "KB")
