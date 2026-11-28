"""Photo -> dense ASCII portrait text (scripts/portrait.txt). First-draft style: bright = dense glyphs, head + shoulders."""
import os, cv2, numpy as np
img = cv2.imread("scripts/source4-full.png"); mask = np.load("scripts/source4-mask.npy")
X0, X1, Y0, Y1 = int(os.environ.get("X0", 20)), int(os.environ.get("X1", 487)), int(os.environ.get("Y0", 16)), int(os.environ.get("Y1", 657))
img, mask = img[Y0:Y1, X0:X1], mask[Y0:Y1, X0:X1]
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
gray = cv2.createCLAHE(clipLimit=float(os.environ.get("CLIP", 3.5)), tileGridSize=(8, 8)).apply(gray)
COLS = int(os.environ.get("COLS", 58)); ASPECT = 0.55
ROWS = int(COLS * gray.shape[0] / gray.shape[1] * ASPECT)
g = cv2.resize(gray, (COLS, ROWS), interpolation=cv2.INTER_AREA).astype(float) / 255
m = cv2.resize(mask.astype(np.uint8) * 255, (COLS, ROWS), interpolation=cv2.INTER_AREA) > 110
edges = cv2.resize(cv2.Canny(gray, 50, 120), (COLS, ROWS), interpolation=cv2.INTER_AREA) > 30
lo, hi = np.percentile(g[m], [3, 97]); g = np.clip((g - lo) / (hi - lo), 0, 1)
RAMP = " .:-=+*xX#%@"          # sparse -> dense
lines = []
for r in range(ROWS):
    s = ""
    for c in range(COLS):
        if not m[r, c]:
            s += " "; continue
        v = min(1.0, g[r, c] ** float(os.environ.get("GAMMA", 1.0)) + (0.15 if edges[r, c] else 0))
        s += RAMP[1 + int(v * (len(RAMP) - 2))]
    lines.append(s.rstrip())
open("scripts/portrait.txt", "w").write("\n".join(lines) + "\n")
print(COLS, ROWS)
