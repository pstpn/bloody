"""Render assets/bench.png from /tmp/bench_results.json (written by scripts/bench.py).
Usage: python3 scripts/bench_chart.py [results.json] [out.png]
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

src = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bench_results.json'
out = sys.argv[2] if len(sys.argv) > 2 else 'assets/bench.png'
res = json.load(open(src))

order = ['bloody', 'Ghostty', 'Alacritty', 'kitty', 'WezTerm', 'Terminal', 'iTerm2']
labels = {'bloody': 'bloody', 'Ghostty': 'Ghostty', 'Alacritty': 'Alacritty', 'kitty': 'kitty',
          'WezTerm': 'WezTerm', 'Terminal': 'Terminal.app', 'iTerm2': 'iTerm2'}
rows = [k for k in order if k in res]
W, H = 1400, 920
BG = (18, 9, 11)
FG = (226, 216, 209)
MUTED = (140, 122, 118)
ACCENT = (226, 59, 46)
GRID = (44, 30, 32)
PANEL = (26, 15, 17)
im = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(im)
try:
    f_title = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 30, index=1)
    f_head = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 18, index=1)
    f_lab = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 16, index=0)
    f_val = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 14, index=1)
    f_small = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 12, index=0)
except Exception:
    f_title = f_head = f_lab = f_val = f_small = ImageFont.load_default()

d.text((40, 28), 'bloody vs macOS terminals', font=f_title, fill=FG)
d.text((40, 68), 'M3 Pro · macOS 27.0.1 · default settings · same 24 MB ANSI file · median of 3-5 runs',
       font=f_small, fill=MUTED)

def panel(x, y, w, h, title, key, unit, fmt, get):
    d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=PANEL)
    d.text((x + 24, y + 20), title, font=f_head, fill=FG)
    vals = [(k, get(res[k])) for k in rows]
    vmax = max(v for _, v in vals) if vals else 1
    left, right = x + 176, x + w - 96
    top = y + 68
    step = (h - 100) / max(1, len(vals))
    bh = min(24, step * 0.55)
    for i, (k, v) in enumerate(vals):
        cy = top + i * step + step * 0.5
        d.text((x + 24, cy - 9), labels[k], font=f_lab, fill=FG if k == 'bloody' else MUTED)
        bw = max(2, (right - left) * (v / vmax))
        col = ACCENT if k == 'bloody' else (120, 94, 90)
        d.rounded_rectangle([left, cy - bh / 2, left + bw, cy + bh / 2], radius=4, fill=col)
        d.text((left + bw + 10, cy - 9), fmt(v) + unit, font=f_val, fill=FG if k == 'bloody' else MUTED)

pw, ph = 650, 370
panel(40, 110, pw, ph, 'Output throughput', 'throughput', ' MB/s', lambda v: f"{v:.0f}", lambda r: r['throughput']['mbps'])
panel(710, 110, pw, ph, 'Launch to first window', 'startup', ' ms', lambda v: f"{v:.0f}", lambda r: r['startup']['median_ms'])
panel(40, 510, pw, ph, 'Memory at rest', 'memory', ' MB', lambda v: f"{v:.0f}", lambda r: r['memory']['footprint_mb'])
panel(710, 510, pw, ph, 'App bundle size', 'size_app_mb', ' MB', lambda v: f"{v:.1f}", lambda r: r['size_app_mb'])
im.save(out)
print('wrote', out)
