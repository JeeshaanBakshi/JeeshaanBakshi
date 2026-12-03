"""Render data/contributions.json as contrib-graph.svg, styled like GitHub's own contribution graph."""
import json, datetime

data = json.load(open("data/contributions.json"))
days = {d["date"]: d for d in data["days"]}
dates = sorted(days)
last = datetime.date.fromisoformat(dates[-1])

# GitHub shows 53 week columns; weeks start on Sunday.
end_sunday = last - datetime.timedelta(days=(last.weekday() + 1) % 7)
start = end_sunday - datetime.timedelta(weeks=52)

CELL, GAP = 10, 3
STEP = CELL + GAP
LEFT, TOP = 32, 24
W = LEFT + 53 * STEP + 8
H = TOP + 7 * STEP + 40

cells, months = [], []
prev_month = None
for w in range(53):
    col_start = start + datetime.timedelta(weeks=w)
    x = LEFT + w * STEP
    # month label above the first full column of each month
    if col_start.month != prev_month and (w == 0 or col_start.day <= 7):
        if w <= 50:
            months.append((w, f'<text x="{x}" y="14" class="lbl">{col_start.strftime("%b")}</text>'))
        prev_month = col_start.month
    for r in range(7):
        day = col_start + datetime.timedelta(days=r)
        if day > last:
            continue
        rec = days.get(day.isoformat())
        lvl = rec["level"] if rec else 0
        cnt = rec["count"] if rec else 0
        y = TOP + r * STEP
        tip = f'{cnt} contribution{"s" if cnt != 1 else ""} on {day.strftime("%B")} {day.day}'
        cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" class="c{lvl}"><title>{tip}</title></rect>')

# drop a label that would collide with the next one
months = [m for i, m in enumerate(months) if i + 1 >= len(months) or months[i + 1][0] - m[0] >= 3]
months = [m[1] for m in months]

total = sum(d["count"] for d in days.values() if start.isoformat() <= d["date"] <= last.isoformat())
dow = [(1, "Mon"), (3, "Wed"), (5, "Fri")]
dow_svg = "".join(f'<text x="0" y="{TOP + r * STEP + 9}" class="lbl">{n}</text>' for r, n in dow)

lx = W - 8 - 5 * STEP - 62
legend = f'<text x="{lx}" y="{H - 8}" class="lbl">Less</text>' + "".join(
    f'<rect x="{lx + 30 + i * STEP}" y="{H - 18}" width="{CELL}" height="{CELL}" rx="2" class="c{i}"/>' for i in range(5)
) + f'<text x="{lx + 30 + 5 * STEP + 3}" y="{H - 8}" class="lbl">More</text>'

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{total} contributions in the last year">
<style>
.lbl{{font:10px -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;fill:#59636e}}
.c0{{fill:#ebedf0}}.c1{{fill:#9be9a8}}.c2{{fill:#40c463}}.c3{{fill:#30a14e}}.c4{{fill:#216e39}}
.t{{font:12px -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;fill:#1f2328}}
@media (prefers-color-scheme: dark){{
.lbl{{fill:#9198a1}}.t{{fill:#f0f6fc}}
.c0{{fill:#161b22}}.c1{{fill:#0e4429}}.c2{{fill:#006d32}}.c3{{fill:#26a641}}.c4{{fill:#39d353}}
}}
</style>
{"".join(months)}{dow_svg}
{"".join(cells)}
<text x="{LEFT}" y="{H - 8}" class="t">{total} contributions in the last year</text>
{legend}
</svg>'''
open("contrib-graph.svg", "w").write(svg)
print("rendered", len(cells), "cells,", total, "contributions")
