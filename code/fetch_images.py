"""Fetch the card photographs chosen in registry/images_selection.csv (decision D11;
design/SITE_PAGES.md, Section 4) and write registry/images.csv.

For every chosen Wikimedia Commons file the script reads the licence again from the
wikitext of the file page itself (never from the search summary) and stops if the page
carries no CC0 or public-domain template, also carries a CC BY template, names Unsplash,
Pixabay or Pexels, or carries a deletion or copyright-violation tag. It then downloads a
960-pixel rendering into a new, empty download folder and writes a WebP copy to
site/assets/img/<used_for>.webp.

Run: python3 -P code/fetch_images.py <new empty download folder>
"""
import sys, os, re, csv, json, time, hashlib, datetime, urllib.request, urllib.parse
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = sys.argv[1]
OUT = os.path.join(ROOT, 'site', 'assets', 'img')
os.makedirs(DL, exist_ok=True); os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'GAIDObservatoryBuild/0.1 (contact@example.com)'}
API = 'https://commons.wikimedia.org/w/api.php'
PD = re.compile(r'\{\{\s*(?:self\s*\|[^}]*?)?(cc-zero|cc0|pd-[a-z0-9\- ]+|public domain|pdmark[^|}]*|flickr-public domain mark)', re.I)
# A stated source on another website is accepted only from Flickr (its public-domain marks are
# checked by the Commons Flickr review), Wikimedia projects, and government or public archives.
OKHOST = re.compile(r'(flickr\.com|wikimedia\.org|wikipedia\.org|\.gov$|\.mil$|\.gov\.[a-z]{2}$|\.gov\.au$|'
                    r'nasa\.gov|loc\.gov|archives\.gov|dvidshub\.net|si\.edu|europeana\.eu|rijksmuseum\.nl|'
                    r'nationaalarchief\.nl|stlouisfed\.org|gahetna\.nl|slq\.qld\.gov\.au|dpla\.dp\.la|dp\.la)', re.I)
BAD = re.compile(r'unsplash|pixabay|pexels|\{\{\s*(delete|copyvio|speedy|no source|no permission|no license)', re.I)


def get(params):
    for i in range(5):
        try:
            u = API + '?' + urllib.parse.urlencode(params)
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception:
            time.sleep(2 + 3 * i)
    raise RuntimeError('Commons API unreachable')


def strip(s):
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', s or '')).strip()


sel = list(csv.DictReader(open(os.path.join(ROOT, 'registry', 'images_selection.csv'), encoding='utf-8')))
titles = sorted({r['commons_title'] for r in sel if r['commons_title']})
info = {}
for i in range(0, len(titles), 25):
    d = get(dict(action='query', titles='|'.join(titles[i:i + 25]), prop='revisions|imageinfo', rvprop='content',
                 rvslots='main', iiprop='url|extmetadata|user', iiurlwidth=960, format='json', formatversion=2))
    norm = {n['to']: n['from'] for n in d['query'].get('normalized', [])}
    for p in d['query']['pages']:
        info[norm.get(p['title'], p['title'])] = p
    time.sleep(0.3)

rows, problems = [], []
today = datetime.date.today().isoformat()
for r in sel:
    t = r['commons_title']
    if not t:
        continue
    p = info.get(t)
    if not p or p.get('missing'):
        problems.append((t, 'file page missing')); continue
    wt = p['revisions'][0]['slots']['main']['content']
    tpl = sorted({m.lower() for m in PD.findall(wt)})
    if not tpl:
        problems.append((t, 'no CC0 or public-domain template')); continue
    if re.search(r'\{\{\s*(self\s*\|[^}]*)?cc-by', wt, re.I):
        problems.append((t, 'also carries a CC BY template')); continue
    if BAD.search(wt):
        problems.append((t, 'stock-site source or deletion tag: ' + BAD.search(wt).group(0))); continue
    m = re.search(r'\|\s*source\s*=([^\n]*)', wt, re.I)
    srcline = m.group(1) if m else ''
    host = re.search(r'https?://([^/\s|\]]+)', srcline)
    if host and not OKHOST.search(host.group(1)):
        problems.append((t, 'stated source is another website: ' + host.group(1))); continue
    ii = p['imageinfo'][0]; em = ii.get('extmetadata', {})
    # downloads are named by the Commons file, so a changed choice never reuses an old download
    raw = os.path.join(DL, hashlib.md5(t.encode('utf-8')).hexdigest() + os.path.splitext(ii['thumburl'].split('?')[0])[1].lower())
    if not os.path.exists(raw):
        for k in range(4):
            try:
                open(raw, 'wb').write(urllib.request.urlopen(urllib.request.Request(ii['thumburl'], headers=UA), timeout=60).read()); break
            except Exception:
                time.sleep(2 + 3 * k)
        time.sleep(0.2)
    im = Image.open(raw); im.load(); im = im.convert('RGB')
    if r.get('crop'):                       # trim scan margins: left, top, right, bottom as fractions
        l_, t_, r_, b_ = (float(x) for x in r['crop'].split(','))
        im = im.crop((round(l_ * im.width), round(t_ * im.height), round(r_ * im.width), round(b_ * im.height)))
    im.thumbnail((960, 960))
    im.save(os.path.join(OUT, r['used_for'] + '.webp'), 'WEBP', quality=72, method=6)
    desc = strip(em.get('ImageDescription', {}).get('value', ''))
    rows.append(dict(image_id='IMG-%03d' % (len(rows) + 1), used_for=r['used_for'], file='site/assets/img/%s.webp' % r['used_for'],
                     commons_url=ii['descriptionurl'], author=strip(em.get('Artist', {}).get('value', ''))[:200] or 'Unknown',
                     licence_template=';'.join(tpl), place_check=r['note'] or 'checked by eye on the contact sheet',
                     retrieved=today, alt_text=(r.get('alt_text') or desc or t[5:].rsplit('.', 1)[0])[:160]))

with open(os.path.join(ROOT, 'registry', 'images.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['image_id', 'used_for', 'file', 'commons_url', 'author', 'licence_template',
                                      'place_check', 'retrieved', 'alt_text'])
    w.writeheader(); w.writerows(rows)
print(len(rows), 'images written;', len(problems), 'refused')
for t, why in problems:
    print('REFUSED', t, '|', why)
