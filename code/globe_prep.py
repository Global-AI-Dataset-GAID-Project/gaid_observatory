"""Prepare the images and country shapes for the 3-D globe on the home page (decision D40).

Inputs (downloaded into an empty folder, never into the project):
  Whole_world_-_land_and_oceans.jpg   NASA Blue Marble, 8192 x 4096, public domain (Wikimedia Commons)
  Land_ocean_ice_cloud_hires.jpg      NASA Blue Marble with clouds, 8192 x 4096, public domain (Wikimedia Commons)
  The_earth_at_night.jpg              NASA Earth at night, 13500 x 6750, public domain (Wikimedia Commons)
  ne50.geojson                        Natural Earth 1:50m admin-0 countries, public domain

Outputs:
  site/assets/globe/day_4k.webp, day_8k.webp      daytime surface
  site/assets/globe/night_4k.webp                 city lights
  site/assets/globe/day_1k.webp, night_2k.webp, clouds_2k.webp   small versions shown first (D41)
  site/assets/globe/clouds_4k.webp                cloud cover (grey = opacity), taken as the brightening of the
                                                  clouded mosaic over the cloud-free one
  site/assets/globe/water_2k.png                  water mask (white = water) from the Natural Earth shapes
  site/data/globe_countries.json                  country shapes (GAID codes), coordinates rounded to 0.02 degree

Run: python3 -P code/globe_prep.py <download folder>
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
SRC = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site', 'assets', 'globe')
os.makedirs(OUT, exist_ok=True)


def load(name):
    return Image.open(os.path.join(SRC, name)).convert('RGB')


day = load('Whole_world_-_land_and_oceans.jpg')
day.save(os.path.join(OUT, 'day_8k.webp'), quality=84, method=6)
day4 = day.resize((4096, 2048), Image.LANCZOS)
day4.save(os.path.join(OUT, 'day_4k.webp'), quality=86, method=6)

night = load('The_earth_at_night.jpg').resize((4096, 2048), Image.LANCZOS)
night.save(os.path.join(OUT, 'night_4k.webp'), quality=86, method=6)

# clouds: how far each pixel of the clouded mosaic is pushed towards white, compared with the cloud-free mosaic
cl = np.asarray(load('Land_ocean_ice_cloud_hires.jpg').resize((4096, 2048), Image.LANCZOS), dtype=np.float32) / 255
base = np.asarray(day4, dtype=np.float32) / 255
mc, mb = cl.min(axis=2), base.min(axis=2)
sat = (cl.max(axis=2) - mc) / np.maximum(cl.max(axis=2), 1e-3)
a = np.clip((mc - mb) / np.maximum(1 - mb, 0.15), 0, 1)
a *= np.clip((0.28 - sat) / 0.16, 0, 1)                # clouds are near-grey; seasonal changes of land colour are not
a[mb > 0.62] = 0                                       # snow and ice already white in the cloud-free map
lat = np.linspace(90, -90, a.shape[0])[:, None]
t = np.clip((np.abs(lat) - 62) / 18, 0, 1); a *= 1 - 0.6 * t * t * (3 - 2 * t)   # soften the polar band, where sea ice and cloud cannot be told apart
a = np.clip((a - 0.08) / 0.75, 0, 1) ** 0.9            # drop faint noise, keep soft edges
Image.fromarray((a * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(0.6)).save(os.path.join(OUT, 'clouds_4k.webp'), quality=82, method=6)
# D41: small versions load first, so the globe shows at once and sharpens as the larger maps arrive
Image.open(os.path.join(OUT, 'day_4k.webp')).convert('RGB').resize((1024, 512), Image.LANCZOS).save(os.path.join(OUT, 'day_1k.webp'), quality=82, method=6)
Image.open(os.path.join(OUT, 'night_4k.webp')).convert('RGB').resize((2048, 1024), Image.LANCZOS).save(os.path.join(OUT, 'night_2k.webp'), quality=82, method=6)
Image.open(os.path.join(OUT, 'clouds_4k.webp')).resize((2048, 1024), Image.LANCZOS).save(os.path.join(OUT, 'clouds_2k.webp'), quality=80, method=6)

# country shapes and water mask
ne = json.load(open(os.path.join(SRC, 'ne50.geojson')))
gaid = json.load(open(os.path.join(ROOT, 'site', 'data', 'countries.json')))
FIX = {'ALD': 'ALA', 'KOS': 'KSV', 'PSX': 'PSE', 'SDS': 'SSD', 'SOL': 'SOM'}
W, H = 2048, 1024
mask = Image.new('L', (W, H), 255)
dr = ImageDraw.Draw(mask)
feats = []


def ring_area_centroid(r):
    a = cx = cy = 0
    for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
        f = x0 * y1 - x1 * y0
        a += f; cx += (x0 + x1) * f; cy += (y0 + y1) * f
    if abs(a) < 1e-12:
        return 0, r[0]
    return abs(a) / 2, (cx / (3 * a), cy / (3 * a))


def rnd(r):
    out = []
    for x, y in r:
        p = [round(x / 0.02) * 0.02, round(y / 0.02) * 0.02]
        p = [round(p[0], 2), round(p[1], 2)]
        if not out or p != out[-1]:
            out.append(p)
    return out if len(out) >= 4 else None


for f in ne['features']:
    a3 = f['properties']['ADM0_A3']
    iso = FIX.get(a3, a3)
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for poly in polys:
        for k, ring in enumerate(poly):
            dr.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in ring], fill=0 if k == 0 else 255)
    # target point: centroid of the largest part
    best = max(polys, key=lambda p: ring_area_centroid(p[0])[0])
    _, (cx, cy) = ring_area_centroid(best[0])
    keep = []
    for poly in polys:
        rr = [q for q in (rnd(r) for r in poly) if q]
        if rr:
            keep.append(rr)
    feats.append({'type': 'Feature', 'id': iso if iso in gaid else None, 'properties': {'n': gaid[iso]['n'] if iso in gaid else f['properties']['NAME'], 'c': [round(cx, 2), round(cy, 2)]},
                  'geometry': {'type': 'MultiPolygon', 'coordinates': keep}})
mask.filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, 'water_2k.png'), optimize=True)

# small territories with no Natural Earth 1:50m shape of their own: a target point only
POINTS = {'BES': (-68.26, 12.18), 'BVT': (3.36, -54.42), 'CXR': (105.62, -10.49), 'CCK': (96.84, -12.17), 'GUF': (-53.13, 3.93),
          'GIB': (-5.35, 36.14), 'GLP': (-61.55, 16.25), 'MTQ': (-61.02, 14.64), 'MYT': (45.17, -12.83), 'REU': (55.53, -21.12),
          'SJM': (15.65, 78.22), 'TKL': (-171.85, -9.2), 'UMI': (166.65, 19.28)}
have = {f['id'] for f in feats}
for iso, (x, y) in POINTS.items():
    if iso in gaid and iso not in have:
        feats.append({'type': 'Feature', 'id': iso, 'properties': {'n': gaid[iso]['n'], 'c': [x, y]}, 'geometry': None})
json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(ROOT, 'site', 'data', 'globe_countries.json'), 'w'), separators=(',', ':'))
unmatched = sorted(k for k, v in gaid.items() if k not in {f['id'] for f in feats} and v['n'] != k)
print('features', len(feats), '| GAID codes without a place on the globe:', unmatched)
for fn in sorted(os.listdir(OUT)):
    print(fn, round(os.path.getsize(os.path.join(OUT, fn)) / 1e6, 2), 'MB')
print('globe_countries.json', round(os.path.getsize(os.path.join(ROOT, 'site', 'data', 'globe_countries.json')) / 1e6, 2), 'MB')
