"""Build dark_mode.svg / light_mode.svg: ASCII portrait (left) + neofetch-style info (right), typed in fast.

Layout and styling follow the 985x530 card format; the portrait is generated from my own photo.
Run from the repo root:  python3 scripts/make_profile_card.py
"""
import os
import cv2
import numpy as np

# ---------- portrait: photo -> glyph grid ----------
img = cv2.imread("scripts/source4-full.png")
mask = np.load("scripts/source4-mask.npy")
X0, X1, Y0, Y1 = 52, 472, 24, 640
img, mask = img[Y0:Y1, X0:X1], mask[Y0:Y1, X0:X1]
mask = (mask > 0).astype(np.uint8)
cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
mask = np.zeros_like(mask)
cv2.drawContours(mask, [max(cnts, key=cv2.contourArea)], -1, 1, -1)
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
mask = cv2.morphologyEx(cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k), cv2.MORPH_OPEN, k)

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
gray = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(4, 4)).apply(cv2.GaussianBlur(gray, (0, 0), 0.9))

CW, RH = 9.0, 20          # glyph cell (px) at 16px monospace
COLS = int(os.environ.get("COLS", 38))
ROWS = int(COLS * gray.shape[0] / gray.shape[1] * CW / RH)
g = cv2.resize(gray, (COLS, ROWS), interpolation=cv2.INTER_AREA).astype(float) / 255
m = cv2.resize(mask * 255, (COLS, ROWS), interpolation=cv2.INTER_AREA) > 120
e = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 1.4), 25, 70)
ed = cv2.resize(e, (COLS, ROWS), interpolation=cv2.INTER_AREA).astype(float) / 255
lo, hi = np.percentile(g[m], [2, 98])
dk = 1 - np.clip((g - lo) / (hi - lo), 0, 1)          # dark features -> dense glyphs

RAMP = " .`'^,:;~-_+<>i!lI?/|()1{}[]rcvunxzjftLCJUYXZO0Qoahkbdpqwm*WMB8&%$#@"
lines = []
for r in range(ROWS):
    s = ""
    for c in range(COLS):
        if not m[r, c]:
            s += " "
            continue
        v = dk[r, c] ** 2.4 + (0.28 if ed[r, c] > 0.1 else 0)
        if dk[r, c] > 0.9 and ed[r, c] < 0.2:
            v = 0.03                                      # flat black cap stays light
        s += RAMP[min(int(v * len(RAMP)), len(RAMP) - 1)]
    lines.append(s.rstrip())

# ---------- info block (right side) ----------
W_CHARS = 62
def row(key, value):
    """key/value line with dotted leader, as tspans: (plain_len, markup)."""
    plain = f". {key}: {value}"
    dots = max(W_CHARS - len(plain) - 2, 3)
    markup = (f'<tspan class="cc">. </tspan><tspan class="key">{key}</tspan>:'
              f'<tspan class="cc"> {"." * dots} </tspan><tspan class="value">{value}</tspan>')
    return len(plain) + dots + 2, markup

def head(title):
    plain = f"{title} " + "-" * (W_CHARS - len(title) - 1)
    return len(plain), f"{title} " + "—" * (W_CHARS - len(title) - 1)

INFO = [
    ("head", "jeeshaan@bakshi"),
    ("row", ("Role", "CS Co-op, University of Waterloo")),
    ("row", ("Class", "2030")),
    ("row", ("Location", "Waterloo, ON, Canada")),
    ("row", ("Looking", "Summer 2027 internship")),
    ("row", ("Prev", "Data Science Intern, Savvy Data Cloud (2025)")),
    ("gap", None),
    ("row", ("Languages.Programming", "Python, JavaScript, TypeScript, C++")),
    ("row", ("Languages.Computer", "SQL, Racket, HTML, CSS")),
    ("row", ("Focus", "backend, full-stack, ML/AI, data")),
    ("gap", None),
    ("row", ("Building", "AI eval tool, MOSAIC (Stellar)")),
    ("row", ("Shipped", "MOSAIC: Soroban contract, 34 tests")),
    ("row", ("Retrieval", "RAG pipeline, MiniLM embeddings")),
    ("gap", None),
    ("head", "- Contact"),
    ("row", ("Portfolio", "jeeshaanbakshi.vercel.app")),
    ("row", ("LinkedIn", "jeeshaan-bakshi")),
    ("row", ("GitHub", "JeeshaanBakshi")),
]

# ---------- svg ----------
FONT = 16
NCH = 8.8                                  # approx advance per glyph for the animation steps
H = max(530, 30 + (len(lines) + 1) * 20 + 10, 30 + (len(INFO) + 1) * 20 + 20)
WIDTH = 985

def reveal(idx, x, y, nchars, begin, dur):
    vals = ";".join(str(round(j * NCH, 1)) for j in range(nchars + 1)) + ";1200"
    kts = ";".join(str(round(j / (nchars + 1), 4)) for j in range(nchars + 2))
    return (f'<clipPath id="k{idx}"><rect x="{x}" y="{y - 18}" height="24" width="0">'
            f'<animate attributeName="width" calcMode="discrete" values="{vals}" keyTimes="{kts}" '
            f'begin="{begin}s" dur="{dur}s" fill="freeze"/></rect></clipPath>')

STATIC = bool(os.environ.get("STATIC"))
def CLIP(n):
    return "" if STATIC else f'clip-path="url(#k{n})"'

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def build(dark):
    c = dict(bg="#161b22", text="#c9d1d9", key="#ffa657", value="#a5d6ff", cc="#616e7f") if dark else \
        dict(bg="#f6f8fa", text="#24292f", key="#953800", value="#0a3069", cc="#c2cfde")
    out = [f'''<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,monospace" width="{WIDTH}px" height="{H}px" font-size="{FONT}px">
<style>
@font-face {{ src: local('Consolas'), local('Consolas Bold'); font-family: 'ConsolasFallback'; font-display: swap; -webkit-size-adjust: 109%; size-adjust: 109%; }}
.key {{fill: {c["key"]};}}
.value {{fill: {c["value"]};}}
.cc {{fill: {c["cc"]};}}
text, tspan {{white-space: pre;}}
</style>
<rect width="{WIDTH}px" height="{H}px" fill="{c["bg"]}" rx="15"/>''']
    clips, texts = [], []
    n = 0
    for i, s in enumerate(lines):
        if not s.strip():
            continue
        lead = len(s) - len(s.lstrip())
        t = s.strip()
        x = round(15 + lead * CW, 1)
        y = 30 + i * 20
        clips.append(reveal(n, x, y, len(t), round(0.05 + i * 0.045, 3), 0.4))
        texts.append(f'<text x="{x}" y="{y}" fill="{c["text"]}" {CLIP(n)}>{esc(t)}</text>')
        n += 1
    y = 30
    for j, (kind, val) in enumerate(INFO):
        if kind == "gap":
            y += 20
            continue
        if kind == "head":
            plain_len, markup = head(val)
            body = f'<text x="390" y="{y}" fill="{c["text"]}" {CLIP(n)}>{esc(markup)}</text>'
        else:
            plain_len, markup = row(*val)
            body = f'<text x="390" y="{y}" fill="{c["text"]}" {CLIP(n)}>{markup}</text>'
        clips.append(reveal(n, 390, y, plain_len, round(0.5 + j * 0.12, 3), 0.55))
        texts.append(body)
        n += 1
        y += 20
    out += clips + texts + ["</svg>"]
    return "\n".join(out)

if __name__ == "__main__":
    for dark, name in ((True, "dark_mode.svg"), (False, "light_mode.svg")):
        open(name, "w").write(build(dark))
    print(COLS, ROWS, H)
    print("\n".join(lines))
