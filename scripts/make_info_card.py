"""Neofetch-style info card -> info-card.svg."""
ROWS = [('jeeshaan', '@github', 'title'), ('----------------------------------', '', 'rule'), ('Role', 'CS Co-op, University of Waterloo', ''), ('Class', '2030', ''), ('Looking', 'Summer 2027 internship', ''), ('', '', 'gap'), ('Languages', '', 'sec'), ('Python', 'data, ML, backend', ''), ('TypeScript', 'Next.js, React, Supabase', ''), ('Rust', 'Soroban smart contracts', ''), ('C++', 'Arduino, embedded', ''), ('SQL', 'PostgreSQL, row-level security', ''), ('', '', 'gap'), ('Building', '', 'sec'), ('MOSAIC', 'credit proof for small shops', ''), ('AI eval tool', 'catch LLM regressions', ''), ('CourseMate', 'study-group finder', ''), ('', '', 'gap'), ('Links', '', 'sec'), ('Web', 'jeeshaanbakshi.vercel.app', ''), ('LinkedIn', 'jeeshaan-bakshi', '')]
W, LH = 490, 22
H = 62 + len(ROWS) * LH + 6
out = []
for i, (k, v, kind) in enumerate(ROWS):
    y, d = 62 + i * LH, round(0.3 + i * 0.1, 2)
    if kind == "gap": continue
    if kind == "title": body = f'<tspan class="u">{k}</tspan><tspan class="d">{v}</tspan>'
    elif kind == "rule": body = f'<tspan class="d">{k}</tspan>'
    elif kind == "sec": body = f'<tspan class="s">{k}</tspan>'
    else: body = f'<tspan class="k">{k}</tspan><tspan class="d"> : </tspan><tspan class="v">{v}</tspan>'
    out.append(f'<text class="l" style="animation-delay:{d}s" x="22" y="{y}">{body}</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>text{{font:13px ui-monospace,Menlo,Consolas,monospace;white-space:pre}}.k{{fill:#58a6ff}}.v{{fill:#c9d1d9}}.d{{fill:#8b949e}}.u{{fill:#00b98a;font-weight:bold;font-size:15px}}.s{{fill:#f0f6fc;font-weight:bold}}
.l{{opacity:0;animation:f .5s ease-out forwards}}@keyframes f{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}</style>
<rect width="{W}" height="{H}" rx="10" fill="#0d1117" stroke="#30363d"/>
<rect width="{W}" height="30" rx="10" fill="#161b22"/><rect y="20" width="{W}" height="10" fill="#161b22"/>
<circle cx="18" cy="15" r="5" fill="#ff5f56"/><circle cx="36" cy="15" r="5" fill="#ffbd2e"/><circle cx="54" cy="15" r="5" fill="#27c93f"/>
<text x="{W//2}" y="19" text-anchor="middle" class="d" style="font-size:11px">$ whoami --verbose</text>
{"".join(out)}
</svg>'''
open("info-card.svg", "w").write(svg)
