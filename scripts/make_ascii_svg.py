"""Turn the cropped, background-removed photo into a self-typing monochrome ASCII SVG."""
import cv2, numpy as np
img = cv2.imread("scripts/source-crop.png"); mask = np.load("scripts/source-mask.npy")
X0, X1, Y0, Y1 = 135, 355, 130, 400   # head + shoulders
img = img[Y0:Y1, X0:X1]; mask = mask[Y0:Y1, X0:X1]
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
gray = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply(gray)
COLS = 90
ROWS = int(COLS * gray.shape[0] / gray.shape[1] * 0.55)
g = cv2.resize(gray, (COLS, ROWS), interpolation=cv2.INTER_AREA).astype(float) / 255
m = cv2.resize(mask.astype(np.uint8) * 255, (COLS, ROWS), interpolation=cv2.INTER_AREA) > 110
lo, hi = np.percentile(g[m], [4, 96]); g = np.clip((g - lo) / (hi - lo), 0, 1)
edges = cv2.resize(cv2.Canny(gray, 60, 140), (COLS, ROWS), interpolation=cv2.INTER_AREA) > 40
RAMP = " .:-=+*cs#%@"   # sparse -> dense; bright areas get dense glyphs on the dark card
FS, CW, RH = 7.2, 4.3, 7.8
rows = []
for r in range(ROWS):
    line = ""
    for c in range(COLS):
        if not m[r, c]:
            line += " "; continue
        v = min(1.0, g[r, c] ** 1.1 + (0.12 if edges[r, c] else 0))
        line += RAMP[1 + int(v * (len(RAMP) - 2))]
    rows.append(line.rstrip())
W, H = int(COLS * CW) + 20, ROWS * RH + 20
parts = []
for i, line in enumerate(rows):
    if not line.strip(): continue
    d = round(i * 0.06, 2)
    lead = len(line) - len(line.lstrip()); x0 = round(10 + lead * CW, 1)
    esc = line.strip().replace("&", "&amp;").replace("<", "&lt;")
    parts.append(
        f'<clipPath id="r{i}"><rect x="{x0}" y="{10 + i*RH}" height="{RH+1}" width="0">'
        f'<animate attributeName="width" from="0" to="{COLS*CW}" begin="{d}s" dur="0.9s" fill="freeze"/></rect></clipPath>'
        f'<text x="{x0}" y="{10 + (i+1)*RH - 2}" clip-path="url(#r{i})" >{esc}</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>text{{font:{FS}px ui-monospace,Menlo,Consolas,monospace;fill:#39d353;white-space:pre}}</style>
<rect width="{W}" height="{H}" rx="10" fill="#0d1117" stroke="#30363d"/>
{"".join(parts)}
</svg>'''
open("portrait-ascii.svg", "w").write(svg)
print(W, H)
