"""Neofetch-style info card -> info-card.svg."""
ROWS = [
 ("jeeshaan", "@github", "title"),
 ("-" * 34, "", "rule"),
 ("Role", "CS Co-op, University of Waterloo", ""),
 ("Class", "2030", ""),
 ("Looking", "Summer 2027 internship", ""),
 ("Prev", "Data Science Intern, Savvy Data Cloud", ""),
 ("", "", "gap"),
 ("Building", "", "sec"),
 ("MOSAIC", "credit proof for small shops", ""),
 ("AI eval tool", "catch LLM regressions", ""),
 ("CourseMate", "study-group finder", ""),
]
W, LH = 490, 22
H = 62 + len(ROWS) * LH + 6
out = []
t = 0.4            # running clock (seconds)
CPS = 0.028        # seconds per typed character
last_y, last_len = 62, 0
for i, (k, v, kind) in enumerate(ROWS):
    if kind == "gap":
        t += 0.25; continue
    y = 62 + i * LH
    if kind == "title": body = f'<tspan class="u">{k}</tspan><tspan class="d">{v}</tspan>'; n = len(k) + len(v)
    elif kind == "rule": body = f'<tspan class="d">{k}</tspan>'; n = len(k)
    elif kind == "sec": body = f'<tspan class="s">{k}</tspan>'; n = len(k)
    else: body = f'<tspan class="k">{k}</tspan><tspan class="d"> : </tspan><tspan class="v">{v}</tspan>'; n = len(k) + 3 + len(v)
    dur = round(max(n * CPS, 0.2), 2)
    vals = ";".join(str(round(j * 7.8, 1)) for j in range(n + 1)) + ";900"
    kts = ";".join(str(round(j / (n + 1), 4)) for j in range(n + 2))
    out.append(f'<clipPath id="k{i}"><rect x="12" y="{y - 15}" height="24" width="0"><animate attributeName="width" calcMode="discrete" values="{vals}" keyTimes="{kts}" begin="{round(t,2)}s" dur="{dur}s" fill="freeze"/></rect></clipPath>'
               f'<text clip-path="url(#k{i})" x="22" y="{y}">{body}</text>')
    t += dur + 0.08
    last_y, last_len = y, n
cx = 22 + last_len * 7.8
out.append(f'<rect class="cur" x="{round(cx + 4, 1)}" y="{last_y - 11}" width="8" height="15" fill="#00a97f" style="animation:blink 1s steps(1) {round(t,2)}s infinite forwards" opacity="0"/>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>text{{font:13px ui-monospace,Menlo,Consolas,monospace;white-space:pre}}.k{{fill:#58a6ff}}.v{{fill:#c9d1d9}}.d{{fill:#8b949e}}.u{{fill:#00b98a;font-weight:bold;font-size:15px}}.s{{fill:#f0f6fc;font-weight:bold}}
@keyframes blink{{0%,50%{{opacity:1}}50.01%,100%{{opacity:0}}}}</style>
<rect width="{W}" height="{H}" rx="10" fill="#0d1117" stroke="#30363d"/>
<rect width="{W}" height="30" rx="10" fill="#161b22"/><rect y="20" width="{W}" height="10" fill="#161b22"/>
<circle cx="18" cy="15" r="5" fill="#ff5f56"/><circle cx="36" cy="15" r="5" fill="#ffbd2e"/><circle cx="54" cy="15" r="5" fill="#27c93f"/>
<text x="{W//2}" y="19" text-anchor="middle" class="d" style="font-size:11px">$ whoami --verbose</text>
{"".join(out)}
</svg>'''
open("info-card.svg", "w").write(svg)
