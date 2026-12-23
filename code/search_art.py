"""Search panel image (decisions D43 and D44): an original abstract colour field, made by this script, so it carries
no third-party rights. It follows the manner of the cover art AI research labs use for their own research pages:
large soft fields of colour that flow into one another, with a fine film grain, and no diagram or literal symbol.

Dark tones only, so the panel text (#F5F0E8) keeps 4.5:1 or more against the brightest 0.5 per cent of the image.
Run: python3 -P code/search_art.py
"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site', 'assets', 'img', 'menu', 'M-search-d.webp')
W, H = 1800, 600
rng = np.random.default_rng(20261222)


def rel_lum(rgb):
    c = np.asarray(rgb, dtype=float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


y, x = np.mgrid[0:H, 0:W].astype(float)
u, v = x / W, y / H

# a slow, smooth warp of the plane, so the colour fields flow rather than sit as round blobs
def smooth_noise(freq, seed):
    r = np.random.default_rng(seed)
    out = np.zeros((H, W))
    for k in range(4):
        fx, fy = r.uniform(0.6, 1.4) * freq * (k + 1), r.uniform(0.6, 1.4) * freq * (k + 1)
        ph = r.uniform(0, 2 * np.pi, 2)
        out += np.sin(2 * np.pi * (fx * u + 0.3 * k * v) + ph[0]) * np.cos(2 * np.pi * (fy * v - 0.2 * k * u) + ph[1]) / (k + 1)
    return out

wu = u + 0.05 * smooth_noise(0.8, 1)
wv = v + 0.08 * smooth_noise(0.7, 2)

# colour fields: (centre u, centre v, width, height, colour); deep tones that read well behind light text
fields = [
    (0.10, 0.70, 0.30, 0.90, (24, 40, 92)),      # deep blue, left
    (0.34, 0.25, 0.26, 0.70, (78, 36, 104)),     # violet, upper middle
    (0.55, 0.80, 0.30, 0.80, (122, 48, 44)),     # ember red, lower middle
    (0.74, 0.30, 0.24, 0.75, (150, 92, 58)),     # warm amber, upper right
    (0.92, 0.75, 0.26, 0.85, (22, 74, 88)),      # deep teal, right
    (0.47, 0.55, 0.22, 0.60, (150, 96, 112)),    # soft rose light, centre
]
img = np.zeros((H, W, 3)) + np.array([8, 9, 14])
for cu, cv, sw, sh, col in fields:
    g = np.exp(-(((wu - cu) / sw) ** 2 + ((wv - cv) / sh) ** 2) * 1.6)
    img += g[..., None] * (np.array(col) - 8) * 0.9

# a faint diagonal sheen across the middle
sheen = np.exp(-(((u - 0.55) + 0.35 * (v - 0.5)) / 0.30) ** 2) * 0.10
img = img * (1 + sheen[..., None])

# fine film grain
img += rng.normal(0, 4.2, (H, W, 1))
img = img.clip(0, 255)

# keep the panel text readable
text = float(rel_lum((245, 240, 232)))
for _ in range(60):
    worst = float(np.percentile(rel_lum(img), 99.5))
    c = (text + 0.05) / (worst + 0.05)
    if c >= 4.8:
        break
    img *= 0.96
Image.fromarray(img.astype(np.uint8)).save(OUT, 'WEBP', quality=86, method=6)
print('saved', OUT, 'text contrast against the brightest 0.5 per cent: %.2f' % c)
