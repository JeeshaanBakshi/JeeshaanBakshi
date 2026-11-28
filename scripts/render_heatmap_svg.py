"""Render data/contributions.json as an animated contrib-heatmap.svg."""
import json, os, datetime
empty = {"days": [], "total": 0, "current_streak": 0, "longest_streak": 0}
data = json.load(open("data/contributions.json")) if os.path.exists("data/contributions.json") else empty
PAL = ["#161b22", "#0b4f3f", "#0a7a5f", "#00b383", "#00e5a8"]
C, G, L, T = 12, 3, 40, 52
days = data["days"]
first = datetime.date.fromisoformat(days[0]["date"]) if days else datetime.date.today()
off = (first.weekday() + 1) % 7
cells, months = [], {}
for i, d in enumerate(days):
    col, row = (i + off) // 7, (i + off) % 7
    dt = datetime.date.fromisoformat(d["date"])
    if (dt.day <= 7 and row == 0) or i == 0:
        months.setdefault(col, dt.strftime("%b"))
    delay = round((col + row) * 0.018, 3)
    x, y = L + col * (C + G), T + row * (C + G)
    cells.append(f'<rect class="c" style="animation-delay:{delay}s" x="{x}" y="{y}" width="{C}" height="{C}" rx="3" fill="{PAL[d["level"]]}"><title>{d["count"]} on {d["date"]}</title></rect>')
cols = max((len(days) + off + 6) // 7, 53)
W, H = L + cols * (C + G) + 20, T + 7 * (C + G) + 44
lab = "".join(f'<text x="{L + c*(C+G)}" y="{T-8}" class="t">{m}</text>' for c, m in months.items())
rows = "".join(f'<text x="8" y="{T + r*(C+G) + 10}" class="t">{n}</text>' for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
leg = "".join(f'<rect x="{W-170+i*16}" y="{H-26}" width="12" height="12" rx="3" fill="{c}"/>' for i, c in enumerate(PAL))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>.t{{font:10px ui-monospace,Menlo,monospace;fill:#8b949e}}.h{{font:12px ui-monospace,Menlo,monospace;fill:#c9d1d9}}
.c{{opacity:0;animation:in .5s ease-out forwards}}@keyframes in{{from{{opacity:0;transform:translateY(-6px)}}to{{opacity:1;transform:none}}}}</style>
<rect width="{W}" height="{H}" rx="10" fill="#0d1117" stroke="#30363d"/>
<text x="{L}" y="26" class="h">{data["total"]} contributions in the last year · current streak {data["current_streak"]} · longest {data["longest_streak"]}</text>
{lab}{rows}{"".join(cells)}
<text x="{W-210}" y="{H-16}" class="t">Less</text>{leg}<text x="{W-84}" y="{H-16}" class="t">More</text>
</svg>'''
open("contrib-heatmap.svg", "w").write(svg)
