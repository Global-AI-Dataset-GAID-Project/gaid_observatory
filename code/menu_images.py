"""Panel versions of the menu photographs (decisions D29 and D30).

The menu photographs differ widely in brightness (mean grey level 27 to 248 of 255), so one
opacity cannot both show every photograph and keep the menu text readable. Each photograph is
therefore prepared for each panel:

1. A 1,280-pixel rendering is fetched from Wikimedia Commons (the file recorded in
   registry/images.csv, already licence-checked by code/fetch_images.py).
2. Its tones are stretched to the full range (2nd to 98th percentile of grey level), so a dull or
   dark photograph does not disappear.
3. Its tones are then mapped into a fixed band:
   -d (near-black panel, light site, parchment text): grey levels DARK_BAND;
   -l (parchment panel, dark site, ink text):        grey levels LIGHT_BAND.
4. The script measures every result and stops unless the contrast between the menu text colour
   and the brightest (or darkest) 0.5 percent of the photograph is at least MIN_CONTRAST (WCAG 2
   formula), and the photograph keeps a visible spread of tones (standard deviation of grey level
   at least MIN_SPREAD).

Run: python3 -P code/menu_images.py <new empty download folder>
"""
import sys, os, csv, json, time, hashlib, urllib.request, urllib.parse
import numpy as np
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = sys.argv[1]
OUT = os.path.join(ROOT, 'site', 'assets', 'img', 'menu')
os.makedirs(DL, exist_ok=True); os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'GAIDObservatoryBuild/0.1 (contact@example.com)'}
DARK_BAND = (14, 92)       # grey levels on the near-black panel (#0D0D0D, text #F5F0E8)
LIGHT_BAND = (168, 242)    # grey levels on the parchment panel (#F0EBE0, text #141414)
TEXT_ON_DARK = (245, 240, 232)
TEXT_ON_LIGHT = (20, 20, 20)
MIN_CONTRAST = 4.5
MIN_SPREAD = 10.0


def rel_lum(rgb):
    c = np.asarray(rgb, dtype=float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def contrast(a, b):
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def stretch(a):
    grey = a.mean(axis=2)
    lo, hi = np.percentile(grey, 2), np.percentile(grey, 98)
    return np.clip((a - lo) / max(hi - lo, 1.0), 0, 1)


def band(a01, lo, hi):
    return (lo + (hi - lo) * a01).round().clip(0, 255).astype(np.uint8)


keys = sorted({r['image_key'] for r in csv.DictReader(open(os.path.join(ROOT, 'registry', 'menu_images.csv'), encoding='utf-8')) if not r['image_key'].startswith('M-')})
reg = list(csv.DictReader(open(os.path.join(ROOT, 'registry', 'indicators_w2v1.csv'), encoding='utf-8')))
keys = sorted(set(keys) | {'D-' + d for d in {r['domain'] for r in reg}})
CROP = {r['used_for']: r.get('crop', '') for r in csv.DictReader(open(os.path.join(ROOT, 'registry', 'images_selection.csv'), encoding='utf-8'))}
images = {r['used_for']: r for r in csv.DictReader(open(os.path.join(ROOT, 'registry', 'images.csv'), encoding='utf-8'))}

titles = {k: 'File:' + urllib.parse.unquote(images[k]['commons_url'].rsplit('/File:', 1)[1]).replace('_', ' ') for k in keys}
thumbs = {}
tl = sorted(set(titles.values()))
for i in range(0, len(tl), 25):
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(
        action='query', titles='|'.join(tl[i:i + 25]), prop='imageinfo', iiprop='url', iiurlwidth=1280, format='json', formatversion=2))
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
    norm = {n['to']: n['from'] for n in d['query'].get('normalized', [])}
    for p in d['query']['pages']:
        thumbs[norm.get(p['title'], p['title'])] = p['imageinfo'][0]['thumburl']
    time.sleep(0.3)

report = []
for k in keys:
    t = titles[k]
    raw = os.path.join(DL, hashlib.md5(t.encode('utf-8')).hexdigest() + '.img')
    if not os.path.exists(raw):
        for n in range(4):
            try:
                open(raw, 'wb').write(urllib.request.urlopen(urllib.request.Request(thumbs[t], headers=UA), timeout=90).read()); break
            except Exception:
                time.sleep(2 + 3 * n)
        time.sleep(0.2)
    im = Image.open(raw); im.load(); im = im.convert('RGB')
    if CROP.get(k):                         # scan margins trimmed as for the card (registry/images_selection.csv)
        l_, t_, r_, b_ = (float(x) for x in CROP[k].split(','))
        im = im.crop((round(l_ * im.width), round(t_ * im.height), round(r_ * im.width), round(b_ * im.height)))
    im.thumbnail((1280, 1280))
    im = ImageEnhance.Color(im).enhance(1.25)          # keep some colour after the tones are compressed
    a = stretch(np.asarray(im, dtype=float))
    row = {'key': k}
    for suffix, (lo, hi), text in (('d', DARK_BAND, TEXT_ON_DARK),):     # D31: near-black panel on both sites
        out = band(a, lo, hi)
        L = rel_lum(out)
        worst = np.percentile(L, 99.5) if suffix == 'd' else np.percentile(L, 0.5)
        c = contrast(float(rel_lum(text)), float(worst))
        spread = float(out.mean(axis=2).std())
        row['contrast_' + suffix] = round(c, 2); row['spread_' + suffix] = round(spread, 1)
        assert c >= MIN_CONTRAST, (k, suffix, c)
        assert spread >= MIN_SPREAD, (k, suffix, spread)
        Image.fromarray(out).save(os.path.join(OUT, '%s-%s.webp' % (k, suffix)), 'WEBP', quality=66, method=6)
    report.append(row)

with open(os.path.join(ROOT, 'registry', 'menu_images_check.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(report[0])); w.writeheader(); w.writerows(report)
for s in ('d',):
    print('panel %s: lowest text contrast %.2f, lowest tone spread %.1f' % (
        s, min(r['contrast_' + s] for r in report), min(r['spread_' + s] for r in report)))
print(len(report), 'photographs, one panel version each')

# D42: the Search panel shows NASA's Earth at night (public domain, File:The_earth_at_night.jpg, credited on the
# About page with the globe), made from the globe's own night map rather than a separate download.
im = Image.open(os.path.join(ROOT, 'site', 'assets', 'globe', 'night_4k.webp')).convert('RGB'); W, H = im.size
im = im.crop((int(0.05 * W), int(0.12 * H), int(0.95 * W), int(0.62 * H))); im.thumbnail((1280, 1280))
a = stretch(np.asarray(ImageEnhance.Color(im).enhance(1.25), dtype=float)); out = band(a, *DARK_BAND)
c = contrast(float(rel_lum(TEXT_ON_DARK)), float(np.percentile(rel_lum(out), 99.5)))
assert c >= MIN_CONTRAST and float(out.mean(axis=2).std()) >= MIN_SPREAD
Image.fromarray(out).save(os.path.join(OUT, 'M-search-d.webp'), 'WEBP', quality=66, method=6)
print('M-search: contrast %.2f' % c)
