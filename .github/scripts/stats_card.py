"""Draw a stats card from the public contribution calendar.

The public github-readme-stats instance cannot see private-repo commits; the
calendar can (when "Include private contributions" is on), and only as counts.
"""
import json, os, subprocess, sys
from datetime import date

user = os.environ.get("GH_USER", "ditikrimal")
out = sys.argv[1] if len(sys.argv) > 1 else "dist/stats.svg"
q = """query($u:String!){ user(login:$u){
  contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount date } } } }
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, first:100){ totalCount nodes{ stargazerCount } }
  pullRequests{ totalCount } } }"""
raw = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={q}", "-F", f"u={user}"])
u = json.loads(raw)["data"]["user"]
cal = u["contributionsCollection"]["contributionCalendar"]
days = [d for w in cal["weeks"] for d in w["contributionDays"]]
active = sum(1 for d in days if d["contributionCount"])
best = max(days, key=lambda d: d["contributionCount"])
# longest run of active days in the last year
run = top = 0
for d in days:
    run = run + 1 if d["contributionCount"] else 0
    top = max(top, run)
stars = sum(n["stargazerCount"] for n in u["repositories"]["nodes"])

rows = [
    ("⚡", "Contributions (last year)", f"{cal['totalContributions']:,}"),
    ("📅", "Days I coded", f"{active}"),
    ("🔥", "Longest run", f"{top} days"),
    ("🚀", "Busiest day", f"{best['contributionCount']} on {date.fromisoformat(best['date']):%b %d}"),
    ("📦", "Public repos", f"{u['repositories']['totalCount']}"),
    ("⭐", "Stars", f"{stars}"),
]
h = 60 + 28 * len(rows)
lines = "\n".join(
    f'<text x="24" y="{70 + 28*i}" class="l">{e}  {k}</text>'
    f'<text x="426" y="{70 + 28*i}" class="v" text-anchor="end">{v}</text>'
    for i, (e, k, v) in enumerate(rows))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="{h}" viewBox="0 0 450 {h}">
<style>.t{{font:600 18px 'Segoe UI',Ubuntu,sans-serif;fill:#70a5fd}}.l{{font:600 14px 'Segoe UI',Ubuntu,sans-serif;fill:#38bdae}}.v{{font:700 14px 'Segoe UI',Ubuntu,sans-serif;fill:#bf91f3}}</style>
<rect width="450" height="{h}" rx="10" fill="#1a1b27"/>
<text x="24" y="36" class="t">Ditik's GitHub, by the numbers</text>
{lines}
</svg>'''
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
open(out, "w", encoding="utf-8").write(svg)
print(cal["totalContributions"], active, top)
