"""Draw one halftone stats card from the public contribution calendar.

The public github-readme-stats instance cannot see private-repo commits; the
calendar can (when "Include private contributions" is on), and only as counts.
Everything (numbers, contribution dots, languages) lives in one card so the
README shows each figure exactly once.
"""
import json, os, subprocess, sys
from datetime import date, timedelta

user = os.environ.get("GH_USER", "ditikrimal")
out = sys.argv[1] if len(sys.argv) > 1 else "dist/stats.svg"
q = """query($u:String!){ user(login:$u){
  contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount date } } } }
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){ totalCount nodes{
    stargazerCount languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } } } } } }"""
raw = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={q}", "-F", f"u={user}"])
u = json.loads(raw)["data"]["user"]
cal = u["contributionsCollection"]["contributionCalendar"]
weeks = cal["weeks"]
days = [d for w in weeks for d in w["contributionDays"]]
counts = {d["date"]: d["contributionCount"] for d in days}

active = sum(1 for d in days if d["contributionCount"])
best = max(days, key=lambda d: d["contributionCount"])
run = longest = 0
for d in days:
    run = run + 1 if d["contributionCount"] else 0
    longest = max(longest, run)
# current streak: today may still be empty, so start from yesterday then
cur, day = 0, date.fromisoformat(days[-1]["date"])
if not counts.get(day.isoformat()):
    day -= timedelta(days=1)
while counts.get(day.isoformat()):
    cur += 1
    day -= timedelta(days=1)

repos = u["repositories"]
stars = sum(n["stargazerCount"] for n in repos["nodes"])
lang = {}
for n in repos["nodes"]:
    for e in n["languages"]["edges"]:
        lang[e["node"]["name"]] = lang.get(e["node"]["name"], 0) + e["size"]
total = sum(lang.values()) or 1
top = sorted(lang.items(), key=lambda kv: -kv[1])[:6]

# ---- drawing -------------------------------------------------------------
W, PAD = 880, 44
INK, MUTE, DIM, BG, RED = "#f0f0ec", "#8a8a86", "#262626", "#0c0c0c", "#d71921"
FONT = "'JetBrains Mono','Cascadia Mono','SFMono-Regular',Consolas,monospace"
el = []

el.append(f'<text x="{PAD}" y="48" class="h">BY THE NUMBERS</text>')
el.append(f'<text x="{W - PAD}" y="48" class="h" text-anchor="end">LAST 12 MONTHS</text>')

tiles = [(f"{cal['totalContributions']:,}", "contributions"), (f"{active}", "days coded"),
         (f"{cur}", "current streak"), (f"{longest}", "longest streak")]
tw = (W - 2 * PAD) / len(tiles)
for i, (v, label) in enumerate(tiles):
    x = PAD + i * tw
    el.append(f'<text x="{x}" y="112" class="n">{v}</text>')
    el.append(f'<text x="{x}" y="138" class="l">{label}</text>')

# contribution calendar as halftone dots
step, top_y = 15, 180
nz = sorted(c for c in counts.values() if c)
def q_at(p): return nz[min(len(nz) - 1, int(p * len(nz)))] if nz else 1
q1, q2, q3 = q_at(0.25), q_at(0.5), q_at(0.75)
grid_w = (len(weeks) - 1) * step
gx = (W - grid_w) / 2
last_month = None
for wi, w in enumerate(weeks):
    for d in w["contributionDays"]:
        dt = date.fromisoformat(d["date"])
        c = d["contributionCount"]
        x, y = gx + wi * step, top_y + ((dt.weekday() + 1) % 7) * step
        if d is best:
            r, fill = 6, RED
        elif not c:
            r, fill = 1.6, DIM
        else:
            r = 2.6 if c <= q1 else 3.6 if c <= q2 else 4.6 if c <= q3 else 5.6
            fill = INK
        el.append(f'<circle cx="{x:.1f}" cy="{y}" r="{r}" fill="{fill}"/>')
    first = date.fromisoformat(w["contributionDays"][0]["date"])
    if first.month != last_month and first.day <= 7 and wi < len(weeks) - 2:
        el.append(f'<text x="{gx + wi * step - 4:.1f}" y="{top_y + 7 * step + 10}" class="m">{first:%b}</text>')
        last_month = first.month
bd = date.fromisoformat(best["date"])
legend_y = top_y + 7 * step + 40
el.append(f'<circle cx="{PAD + 6}" cy="{legend_y - 4}" r="5" fill="{RED}"/>')
el.append(f'<text x="{PAD + 20}" y="{legend_y}" class="s">busiest day: {best["contributionCount"]} on {bd:%b %d}</text>')
el.append(f'<text x="{W - PAD}" y="{legend_y}" class="s" text-anchor="end">'
          f'{repos["totalCount"]} public repos  ·  {stars} stars</text>')

# languages: one dotted bar, shades from white to grey, top one in red
ly = legend_y + 52
el.append(f'<text x="{PAD}" y="{ly}" class="h">LANGUAGES</text>')
shades = [RED, INK, "#c4c4c0", "#9a9a96", "#707070", "#4a4a4a"]
bar_y, n_dots, dstep = ly + 26, int((W - 2 * PAD) / 10) + 1, 10
shown = sum(s for _, s in top) or 1
bounds, acc = [], 0
for i, (_, s) in enumerate(top):
    acc += s / shown
    bounds.append(acc)
for j in range(n_dots):
    f = (j + 0.5) / n_dots
    k = next(i for i, b in enumerate(bounds) if f <= b + 1e-9)
    el.append(f'<circle cx="{PAD + j * dstep}" cy="{bar_y}" r="3.6" fill="{shades[k]}"/>')
cw = (W - 2 * PAD) / len(top)
for i, (name, s) in enumerate(top):
    x = PAD + i * cw
    el.append(f'<circle cx="{x + 4}" cy="{bar_y + 30}" r="4" fill="{shades[i]}"/>')
    el.append(f'<text x="{x + 14}" y="{bar_y + 34}" class="s"><tspan fill="{INK}">{name}</tspan> {100 * s / total:.0f}%</text>')

H = bar_y + 62
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
.h{{font:600 12px {FONT};fill:{MUTE};letter-spacing:2px}}
.n{{font:700 40px {FONT};fill:{INK}}}
.l{{font:500 13px {FONT};fill:{MUTE}}}
.m{{font:500 10px {FONT};fill:#555}}
.s{{font:500 12px {FONT};fill:{MUTE}}}
</style>
<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="#1e1e1e"/>
{chr(10).join(el)}
</svg>'''
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
open(out, "w", encoding="utf-8").write(svg)
print(cal["totalContributions"], active, cur, longest)
