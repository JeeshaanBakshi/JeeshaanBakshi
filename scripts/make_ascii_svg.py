"""Cropped, background-removed photo -> crisp monochrome ASCII portrait SVG that types itself in."""
import os, cv2, numpy as np
img = cv2.imread("scripts/source-crop.png"); mask = np.load("scripts/source-mask.npy")
X0, X1, Y0, Y1 = 150, 345, 108, 372            # cap, face, neck, a bit of hoodie
img, mask = img[Y0:Y1, X0:X1], mask[Y0:Y1, X0:X1]
mask = (mask > 0).astype(np.uint8)
cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
orig = mask.copy(); mask = np.zeros_like(mask); cv2.drawContours(mask, [max(cnts, key=cv2.contourArea)], -1, 1, -1)   # largest blob, holes filled
img[(mask == 1) & (orig == 0)] = (30, 30, 32)   # paint holes (cap logo cut-out) cap-dark
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
mask = cv2.morphologyEx(cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k), cv2.MORPH_OPEN, k)            # smooth ragged edges
mask = (cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 6) > 0.5).astype(np.uint8)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
gray = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(4, 4)).apply(cv2.GaussianBlur(gray, (0, 0), 0.9))
CW, RH, FS = 10.4, 18, 17
COLS = int(os.environ.get("COLS", 44))
ROWS = int(COLS * gray.shape[0] / gray.shape[1] * CW / RH)
g = cv2.resize(gray, (COLS, ROWS), interpolation=cv2.INTER_AREA).astype(float) / 255
m = cv2.resize(mask.astype(np.uint8) * 255, (COLS, ROWS), interpolation=cv2.INTER_AREA) > 120
ed = cv2.resize(cv2.Canny(gray, 40, 110), (COLS, ROWS), interpolation=cv2.INTER_AREA) > 22
lo, hi = np.percentile(g[m], [2, 98]); g = 1 - np.clip((g - lo) / (hi - lo), 0, 1)   # dark features -> dense
GAMMA = float(os.environ.get("GAMMA", 1.3))
RAMP = " .:-=+*#%@"
lines = []
for r in range(ROWS):
    s = ""
    for c in range(COLS):
        if not m[r, c]: s += " "; continue
        v = max(g[r, c] ** GAMMA, 0.12) + (0.25 if ed[r, c] else 0)
        s += RAMP[min(int(v * len(RAMP)), len(RAMP) - 1)]
    lines.append(s)
W, H = int(COLS * CW) + 24, int(ROWS * RH) + 24
static = os.environ.get("STATIC")
body = []
for i, s in enumerate(lines):
    t = s.strip()
    if not t: continue
    lead = len(s) - len(s.lstrip())
    x = round(12 + lead * CW, 1); y = round(12 + (i + 1) * RH - 1.2, 1)
    esc = t.replace("&", "&amp;").replace("<", "&lt;")
    d = round(0.1 + i * 0.05, 3)
    nchar = len(t)
    if static:
        body.append(f'<text class="r" x="{x}" y="{y}" textLength="{round(nchar*CW,1)}" lengthAdjust="spacing">{esc}</text>')
    else:
        vals = ";".join(str(round(j * CW, 1)) for j in range(nchar + 1)) + ";900"
        kts = ";".join(str(round(j / (nchar + 1), 4)) for j in range(nchar + 2))
        body.append(f'<clipPath id="c{i}"><rect x="{x}" y="{round(y - RH, 1)}" height="{round(RH + 4, 1)}" width="0"><animate attributeName="width" calcMode="discrete" values="{vals}" keyTimes="{kts}" begin="{d}s" dur="0.45s" fill="freeze"/></rect></clipPath>'
                    f'<text class="r" clip-path="url(#c{i})" x="{x}" y="{y}" textLength="{round(nchar*CW,1)}" lengthAdjust="spacing">{esc}</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>
.r{{font:{FS}px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:#00a97f;white-space:pre}}
</style>
<rect width="{W}" height="{H}" rx="10" fill="#0a0e14" stroke="#1f2a37"/>
{"".join(body)}
</svg>'''
open("portrait-ascii.svg", "w").write(svg)
print(W, H, COLS, ROWS)
