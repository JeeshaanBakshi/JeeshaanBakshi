"""Portrait SVG: scripts/portrait.txt -> mint-green ASCII portrait that types itself in. Run from the repo root."""
import os
lines = [l.rstrip("\n") for l in open("scripts/portrait.txt")]   # hand-picked ASCII art, used as-is

CW, RH, FS = float(os.environ.get("CW", 7.4)), float(os.environ.get("RH", 13)), float(os.environ.get("FS", 12.4))
COLS = max(len(s) for s in lines)
ROWS = len(lines)
W, H = int(COLS * CW) + 24, int(ROWS * RH) + 24
static = os.environ.get("STATIC")
body = []
for i, s in enumerate(lines):
    t = s.strip()
    if not t:
        continue
    lead = len(s) - len(s.lstrip())
    x = round(12 + lead * CW, 1); y = round(12 + (i + 1) * RH - 1.2, 1)
    esc = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    if static:
        body.append(f'<text xml:space="preserve" class="r" x="{x}" y="{y}" textLength="{round(len(t)*CW,1)}" lengthAdjust="spacing">{esc}</text>')
        continue
    d = round(0.1 + i * 0.04, 3)
    n = len(t)
    vals = ";".join(str(round(j * CW, 1)) for j in range(n + 1)) + ";900"
    kts = ";".join(str(round(j / (n + 1), 4)) for j in range(n + 2))
    body.append(f'<clipPath id="c{i}"><rect x="{x}" y="{round(y - RH, 1)}" height="{round(RH + 4, 1)}" width="0">'
                f'<animate attributeName="width" calcMode="discrete" values="{vals}" keyTimes="{kts}" begin="{d}s" dur="0.45s" fill="freeze"/></rect></clipPath>'
                f'<text xml:space="preserve" class="r" clip-path="url(#c{i})" x="{x}" y="{y}" textLength="{round(len(t)*CW,1)}" lengthAdjust="spacing">{esc}</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>
.r{{font:{FS}px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:#00a97f;white-space:pre}}
</style>
<rect width="{W}" height="{H}" rx="10" fill="#0a0e14" stroke="#1f2a37"/>
{"".join(body)}
</svg>'''
open("portrait-ascii.svg", "w").write(svg)
print(W, H, COLS, ROWS)
