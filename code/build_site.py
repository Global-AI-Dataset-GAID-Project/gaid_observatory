"""GAID Observatory page build (design/ARCHITECTURE.md, Section 2; design/SITE_PAGES.md;
design/CITATION_AND_CREDIT.md). Run after code/build_data.py.

Writes into site/:
  index.html                       home
  topics/index.html, topics/<domain>/index.html
  grapher/<slug>/index.html, grapher/<slug>/citation.bib
  country/index.html, country/<ISO3>/index.html
  sources/<Source_ID>/index.html
  methodology/, download/, api/, about/, cite/, search/, all/ (index.html each), 404.html
  data/countries.json, data/scatter_pairs.json
  api/v1/indicators/<slug>.xlsx    licence groups 1 to 3 only (D5, D24)
  sitemap.xml, robots.txt

Run: python3 -P code/build_site.py <path to the unzipped gaid_w2_v1 folder>
"""
import sys, os, re, json, html, glob, datetime, shutil, urllib.parse
import pandas as pd
import markdown
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import public_text as pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = sys.argv[1]
SITE_DIR = os.path.join(ROOT, 'site')
SITE = 'https://observatory.aiinsocietyhub.com'
DOI = 'https://doi.org/10.7910/DVN/CO99MB'
DATASET_CITATION_HTML = ('Hung, J. (2026). <i>Global AI Dataset (GAID) dataset w2 v1, 1946–2026</i> (Version 1) [Data set]. '
                         'Harvard Dataverse. <a href="%s">%s</a>' % (DOI, DOI))
PUB_YEAR = '2026'          # first publication year (the site opened on 30 December 2026)
LAST_UPDATED = '2026-12-30'  # day of the last change to the text or data of the pages; search services read it in sitemap.xml
INDEXNOW_KEY = '02a3d45f2ae037967b89af8c4234c6b7'  # public by design: the file of this name on the site shows IndexNow that the site sent the addresses
OWN_FILES = ('analytics.js',)   # the visit counter has a fingerprint of its own (_own_version)
HOME_FILES = ('intro.js', 'globe.js')   # used by the home page only, so a change to one of them renews only the home page (D80)
def _content_version():
    # D42: the version suffix is a fingerprint of every asset and data file, so a browser may keep a file for as long
    # as it likes and still always gets the new one after any change (rebuild after editing any asset)
    import hashlib
    h = hashlib.sha1()
    for base in ('assets', 'data'):
        for dp, dn, fn in sorted(os.walk(os.path.join(SITE_DIR, base))):
            dn.sort()
            for f in sorted(fn):
                if base == 'data' and f == 'globe.json':
                    continue
                if base == 'assets' and f in HOME_FILES + OWN_FILES:
                    continue   # each home page file has a fingerprint of its own (_own_version)
                q = os.path.join(dp, f); st = os.stat(q)
                h.update(('%s|%d|%d' % (os.path.relpath(q, SITE_DIR), st.st_size, st.st_mtime_ns)).encode())
    return h.hexdigest()[:10]
VERSION = _content_version()   # cache-busting suffix for assets and data
def _own_version(name):
    import hashlib
    with open(os.path.join(SITE_DIR, 'assets', name), 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()[:10]
e = html.escape

reg = pd.read_csv(os.path.join(ROOT, 'registry', 'indicators_w2v1.csv'))
pairs = pd.read_csv(os.path.join(ROOT, 'registry', 'scatter_pairs_w2v1.csv'))
wb = pd.read_csv(os.path.join(ROOT, 'registry', 'inputs', 'wb_class.csv'))
wb['region'] = wb.region.str.strip(); wb['income'] = wb.income.str.strip(); wb = wb.set_index('ISO3')
src = pd.read_csv(os.path.join(PKG, 'GAID_w2_v1_dataset', 'gaid_w2_v1_sources.csv')).set_index('Source_ID')

IND = {}
for f in glob.glob(os.path.join(SITE_DIR, 'data', 'indicators', '*.json')):
    d = json.load(open(f, encoding='utf-8'))
    IND[d['id']] = d
ORDER = list(reg.indicator_id)
assert set(ORDER) == set(IND), 'registry and built indicators differ'

SECTIONS = {
 'Frontier capability': ['models_benchmarks', 'compute_infrastructure', 'semiconductors_supply_chain', 'energy_environment'],
 'Research and innovation': ['research', 'patents', 'open_source_developers', 'investment'],
 'People and use': ['adoption', 'public_opinion', 'labour', 'talent_education', 'inclusion'],
 'Governance': ['policy_regulation', 'data_governance', 'responsible_ai', 'military_ai', 'international_cooperation', 'public_sector_ai'],
 'Digital economy': ['digital_foundations', 'trade'],
 'Composite indices': ['composite_indices'],
}
SECTION_OF = {d: s for s, ds in SECTIONS.items() for d in ds}
DOMAIN_LABEL = dict(zip(reg.domain, reg.domain_label))
DOMAIN_IDS = {d: [i for i in ORDER if IND[i]['domain'] == d] for d in DOMAIN_LABEL}

# card photographs (D11; design/SITE_PAGES.md, Section 4; registry/images.csv, written by code/fetch_images.py).
# An indicator without its own photograph uses its domain's. The build stops if any card has no image.
IMAGES = {r['used_for']: r for r in pd.read_csv(os.path.join(ROOT, 'registry', 'images.csv'), dtype=str).fillna('').to_dict('records')}
def image_row(key):
    if key in IMAGES:
        return IMAGES[key]
    if key in IND:
        return IMAGES['D-' + IND[key]['domain']]
    return IMAGES['D-' + key]
for _k in list(IND) + list(DOMAIN_LABEL):
    _r = image_row(_k)
    assert os.path.exists(os.path.join(ROOT, _r['file'])), 'no image file for %s' % _k
def thumb_img(key):
    r = image_row(key)
    return '<img src="/%s?v=%s" alt="%s" loading="lazy" decoding="async">' % (r['file'][len('site/'):], VERSION, e(r['alt_text']))
assert sorted(SECTION_OF) == sorted(DOMAIN_LABEL)


def smart(t):
    if not isinstance(t, str):
        return t
    t = re.sub(r'(^|[\s(\[{])"', '\\1“', t); t = t.replace('"', '”')
    t = re.sub(r"(^|[\s(\[{])'", '\\1‘', t); t = t.replace("'", '’')
    return t


# ── names, regions ─────────────────────────────────────────────────
NAMES = {}
for d in IND.values():
    NAMES.update(d['names'])
COUNTRIES = sorted(NAMES, key=lambda i: NAMES[i])
SHOWN = {i: smart(n) for i, n in NAMES.items()}   # names on pages; data files keep the spelling of the GAID dataset
SHOWN.update({i: n for i, n in {'COD': 'DR Congo', 'IMN': 'Isle of Man'}.items() if i in SHOWN})   # the GAID dataset writes “Dr Congo” and “Isle Of Man”
cjson = {i: {'n': SHOWN[i], 'r': wb.region.get(i), 'i': wb.income.get(i)} for i in COUNTRIES}
for i in wb.index:
    if i not in cjson:
        cjson[i] = {'n': i, 'r': wb.region.get(i), 'i': wb.income.get(i)}
json.dump(cjson, open(os.path.join(SITE_DIR, 'data', 'countries.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
SLUGS = {i: IND[i]['slug'] for i in ORDER}
# each pair uses the series checked by code/scatter_pairs_check.py (registry/inputs/headline_metric_numeric.csv)
HEADNUM = pd.read_csv(os.path.join(ROOT, 'registry', 'inputs', 'headline_metric_numeric.csv')).set_index('id').metric
pairs['x_metric'] = pairs.x_indicator.map(HEADNUM); pairs['y_metric'] = pairs.y_indicator.map(HEADNUM)
for _, p_ in pairs.iterrows():
    for side in ('x', 'y'):
        assert p_[side + '_metric'] in [o['metric'] for o in IND[p_[side + '_indicator']]['options']], (p_.pair_id, side)
json.dump({'pairs': pairs.drop(columns=['status']).to_dict('records'), 'slugs': SLUGS},
          open(os.path.join(SITE_DIR, 'data', 'scatter_pairs.json'), 'w', encoding='utf-8'), ensure_ascii=False)


# ── number formats (same rules as assets/chart.js) ─────────────────
def sig3(x):
    if x == 0:
        return '0'
    t = '%.3g' % x
    if 'e' in t:
        return sci(x)
    v = float(t)
    return '{:,}'.format(int(v)) if v.is_integer() else t


def kind(o):
    u = (o.get('unit') or '').lower()
    if o.get('type') == 'Rank' or u == 'rank':
        return 'rank'
    if re.search(r'percent|per cent|%', u):
        return 'pct'
    if re.search(r'us\$|usd|us dollars|dollar', u):
        return 'usd'
    if 'flop' in u and 'tflop' not in u:
        return 'sci'
    return 'num'


def mult(o):
    u = (o.get('unit') or '').lower()
    return 1e6 if u.startswith('millions') else 1e3 if u.startswith('thousand') else 1


SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')


def sci(x):
    if x == 0:
        return '0'
    ex = int(__import__('math').floor(__import__('math').log10(abs(x))))
    return sig3(x / 10 ** ex) + ' × 10' + str(ex).translate(SUP)


def plain(x):
    a = abs(x)
    if a >= 1e15:
        return sci(x)
    for lim, w in ((1e12, 'trillion'), (1e9, 'billion'), (1e6, 'million')):
        if a >= lim:
            return sig3(x / lim) + ' ' + w
    if float(x).is_integer():
        return '{:,}'.format(int(x))
    return sig3(x)


def ordinal(n):
    n = int(round(n))
    suf = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return '%d%s' % (n, suf)


def fmt(v, o):
    k = kind(o)
    if k == 'rank':
        return ordinal(v)
    if k == 'pct':
        return sig3(v) + '%'
    x = v * mult(o)
    if k == 'usd':
        return 'US$' + plain(x)
    if k == 'sci':
        return sci(x)
    return plain(x)


def cat_labels(o):
    if o['type'] == 'Binary':
        return {1.0: 'Listed', 0.0: 'Not listed'}
    if o['type'] != 'Categorical code':
        return None
    return {float(k): v for k, v in o.get('codes') or []}


# D49: the codebook's technical source notes are replaced on the site by plain summaries written for readers
_ss = os.path.join(ROOT, 'registry', 'source_summaries.json')
SOURCE_SUMMARY = json.load(open(_ss, encoding='utf-8')) if os.path.exists(_ss) else {}
DISPLAY = json.load(open(os.path.join(ROOT, 'registry', 'source_display.json'), encoding='utf-8'))   # plain names and licences of the sources


def source_text(sid):
    return '<p>%s</p>' % e(SOURCE_SUMMARY[sid]) + (
        '<p>The <a href="%s">codebook of the GAID dataset</a> on Harvard Dataverse explains how the data from this source were collected and checked.</p>' % DOI)


def licence_text(sid):
    d = DISPLAY[sid]
    t = e(d['licence_text'])
    return t + (' <a href="%s" rel="noopener">Read the terms</a>.' % e(d['licence_link']) if d.get('licence_link') else '')


def web_link(u):
    return '<a href="%s" rel="noopener">%s</a>' % (e(u), e(u)) if u else ''


# ── page template ──────────────────────────────────────────────────


def toc_id(text):
    """Heading id as written by the markdown 'toc' extension."""
    t = re.sub(r'[^\w\s-]', '', text.lower()).strip()
    return re.sub(r'[-\s]+', '-', t)


# Menu panel photographs (D29, revised D30): mappings in registry/menu_images.csv; panel versions of each
# photograph are made by code/menu_images.py (site/assets/img/menu/<key>-d.webp for the near-black panel,
# -l.webp for the parchment panel). Topic links use the photograph of their domain (D-<domain>).
_mi = pd.read_csv(os.path.join(ROOT, 'registry', 'menu_images.csv'), dtype=str)
MENU_SECTION_IMG = dict(_mi[_mi.panel == 'topics-section'][['item', 'image_key']].values)
MENU_REGION_IMG = dict(_mi[_mi.panel == 'countries-region'][['item', 'image_key']].values)
MENU_LINK_IMG = dict(_mi[_mi.panel == 'link'][['item', 'image_key']].values)
MENU_SEARCH_IMG = _mi[_mi.panel == 'search'].image_key.iloc[0]
MENU_DOMAIN_IMG = dict(_mi[_mi.panel == 'topics-domain'][['item', 'image_key']].values)   # menu-only replacements
MM_BG = '<div class="mm-bg" aria-hidden="true"></div><div class="mm-bg" aria-hidden="true"></div>'
def bg(key):
    key = key if key in IMAGES or key.startswith(('D-', 'M-', 'O-')) else 'D-' + key   # M-: menu-only image (D42)
    assert os.path.exists(os.path.join(SITE_DIR, 'assets', 'img', 'menu', key + '-d.webp')), 'run code/menu_images.py: ' + key
    return ' data-bg="/assets/img/menu/%s"' % key


def build_menus():
    """Header menus after Our World in Data (studied 21 December 2026): two large panels
    (a list on the left, its contents on the right), a search bar, and three short lists."""
    sec_items, sec_panes = '', ''
    for k, (sec, doms) in enumerate(SECTIONS.items()):
        sec_items += '<li><button type="button" class="mm-left%s" data-pane="t%d"%s>%s<span aria-hidden="true">→</span></button></li>' % (' on' if k == 0 else '', k, bg(MENU_SECTION_IMG[sec]), e(sec))
        sec_panes += '<div class="mm-pane%s" id="t%d"><p class="mm-head">%s</p><ul>%s</ul></div>' % (
            ' on' if k == 0 else '', k, e(sec), ''.join('<li><a href="/topics/%s/"%s>%s</a></li>' % (d, bg(MENU_DOMAIN_IMG.get(d, d)), e(DOMAIN_LABEL[d])) for d in doms))
    topics = ('<div class="mm mm-wide" id="menu-topics" hidden>' + MM_BG + '<div class="mm-grid"><div class="mm-col"><p class="mm-label">Browse by topic</p><ul>%s</ul>'
              '<a class="cta-link" href="/topics/">All topics</a></div><div class="mm-right">%s</div></div></div>') % (sec_items, sec_panes)
    regions = sorted({wb.region.get(i) for i in COUNTRIES if isinstance(wb.region.get(i), str)})
    groups = [(r, [i for i in COUNTRIES if wb.region.get(i) == r]) for r in regions]
    other = [i for i in COUNTRIES if not isinstance(wb.region.get(i), str)]
    if other:
        groups.append(('Other territories', other))
    reg_items, reg_panes = '', ''
    for k, (r, isos) in enumerate(groups):
        reg_items += '<li><button type="button" class="mm-left%s" data-pane="c%d"%s>%s<span aria-hidden="true">→</span></button></li>' % (' on' if k == 0 else '', k, bg(MENU_REGION_IMG[r]), e(r))
        reg_panes += '<div class="mm-pane%s" id="c%d"><p class="mm-head">%s</p><ul class="mm-cols">%s</ul></div>' % (
            ' on' if k == 0 else '', k, e(r), ''.join('<li><a href="/country/%s/">%s</a></li>' % (i, e(SHOWN[i])) for i in isos))
    countries = ('<div class="mm mm-wide" id="menu-countries" hidden>' + MM_BG + '<div class="mm-grid"><div class="mm-col"><p class="mm-label">Browse by region</p>'
                 '<input type="search" class="mm-find" placeholder="Find a country" aria-label="Find a country"><ul>%s</ul>'
                 '<a class="cta-link" href="/country/">All countries and territories</a></div><div class="mm-right">%s'
                 '<div class="mm-pane" id="c-find"><p class="mm-head">Matching countries and territories</p><ul class="mm-cols"></ul></div></div></div></div>') % (reg_items, reg_panes)
    search = ('<div class="mm mm-wide" id="menu-search" hidden%s>' % bg(MENU_SEARCH_IMG) + MM_BG + '<div class="mm-search"><p class="mm-label">Search the Observatory</p>'
              '<div id="mm-search-ui"></div><noscript><form action="/search/"><input name="q" type="search"></form></noscript></div></div>')
    mtoc = [('How indicators are selected', '/methodology/')]
    for h in ['1. Why the Observatory selects indicators', '3. Step 1: Which measures are eligible',
              '4. Step 2: One measure for each question', '5. The 87 selected indicators',
              '6. What happens to the metrics that are not selected', '8. Data and code']:
        mtoc.append((h.split('. ', 1)[1].capitalize() if False else h.split('. ', 1)[1], '/methodology/#' + toc_id(h)))
    mtoc.append(('GAID codebook on Harvard Dataverse', DOI))
    def small(mid, label, items):
        return '<div class="mm mm-small" id="%s" hidden%s>%s<p class="mm-label">%s</p><ul>%s</ul></div>' % (
            mid, bg(MENU_LINK_IMG[items[0][0]]), MM_BG, e(label), ''.join('<li><a href="%s"%s>%s</a></li>' % (h, bg(MENU_LINK_IMG[t]), e(t)) for t, h in items))
    meth = small('menu-methodology', 'Methodology', mtoc)
    data = small('menu-data', 'Data', [('Download the GAID dataset', '/download/'), ('API', '/api/'), ('Sources', '/sources/'),
                                        ('GAID wave 2 v1 on Harvard Dataverse', DOI)])
    about = small('menu-about', 'About', [('About the Observatory', '/about/'), ('How to cite', '/cite/'), ('All pages', '/all/'),
                                          ('AI in Society', 'https://aiinsocietyhub.com/')])
    return topics + countries + search + meth + data + about


NAV = [('Topics', '/topics/', 'menu-topics'), ('Countries', '/country/', 'menu-countries'), ('Search', '/search/', 'menu-search'),
       ('Methodology', '/methodology/', 'menu-methodology'), ('Data', '/download/', 'menu-data'), ('About', '/about/', 'menu-about'),
       ('Back to Main Site', 'https://aiinsocietyhub.com/', None)]
MENUS = None


def bib_text(t):
    """BibTeX reads & % $ # _ as commands, so each one takes a backslash in a title or note."""
    return re.sub(r'([&%$#_])', r'\\\1', t)


def scholar_tags(title, url, extra='', date=None):
    return ('<meta name="citation_title" content="%s">\n<meta name="citation_author" content="Hung, Jason">\n'
            '<meta name="citation_publication_date" content="%s">\n'
            '<meta name="citation_technical_report_institution" content="GAID Observatory, AI in Society">\n'
            '<meta name="citation_fulltext_html_url" content="%s">\n<meta name="citation_language" content="en">\n%s'
            % (e(title), (date or PUB_YEAR).replace('-', '/'), e(url), extra))


PAGE_KIND = {'/topics/': 'CollectionPage', '/country/': 'CollectionPage', '/sources/': 'CollectionPage', '/all/': 'CollectionPage', '/about/': 'AboutPage'}


def whole_sentences(t, most=300):
    """The text up to the last sentence that ends within the limit, so that a description never stops inside a word."""
    out = ''
    for part in re.split(r'(?<=[.?!])\s+(?=[A-Z“])', t.strip()):
        if len(out) >= 100 and len(out) + 1 + len(part) > most:
            break
        out = (out + ' ' + part).strip()
    return out


def page(path, title, body, desc='', active=None, head_extra='', scripts='', scholar=None, typewriter=False, search_body=True, image=None, main_class='wrap',
         trail=(), kind='website', about=None, date=None, index=True):
    """trail: the pages above this page as (name, path), then the name of this page, for the hidden breadcrumb record (D85).
    about: a schema.org record of the subject of a page without an authored record. index=False keeps a page out of search results."""
    url = SITE + path
    # link preview: a chart page shows its own chart, every other page the site image (made by code/preview_images.mjs)
    img, img_alt = image or ('site', 'The globe of the GAID Observatory, AI in Society')
    global MENUS
    if MENUS is None:
        MENUS = build_menus()
    nav = ''.join(('<li><a href="%s" class="mm-trigger%s" data-menu="%s" aria-expanded="false" aria-haspopup="true">%s<span class="caret" aria-hidden="true"></span></a></li>'
                   % (h, ' active' if t == active else '', m, t)) if m else
                  '<li><a href="%s">%s</a></li>' % (h, t) for t, h, m in NAV)
    plain = desc or 'GAID Observatory: AI data for every country, from the Global AI Dataset (GAID) wave 2.'
    desc = e(plain)
    records = scholar or ''
    if index and 'application/ld+json' not in records:   # a page without an authored record says what kind of page it is
        records += ld_script(dict({'@type': PAGE_KIND.get(path, 'WebPage'), '@id': url, 'name': title.split(' | ')[0], 'url': url, 'description': plain,
                                   'inLanguage': 'en-GB', 'isAccessibleForFree': True, 'dateModified': LAST_UPDATED, 'publisher': PUBLISHER},
                                  **({'about': about} if about else {})))
    if trail:
        records += ld_script({'@type': 'BreadcrumbList', 'itemListElement': [
            dict({'@type': 'ListItem', 'position': n, 'name': t}, **({'item': SITE + h} if h else {})) for n, (t, h) in enumerate(trail, 1)]})
    doc = '''<!DOCTYPE html>
<html lang="en-GB" class="eos nyx">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="robots" content="%(robots)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="%(kind)s">
%(dates)s<meta property="og:url" content="%(url)s">
<meta property="og:site_name" content="GAID Observatory">
<meta property="og:image" content="%(site)s/previews/%(img)s.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="%(img_alt)s">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="%(site)s/previews/%(img)s.png">
<meta name="theme-color" content="#080808">
<link rel="icon" href="/assets/brand/ais-logo-32.png" sizes="32x32">
<link rel="icon" href="/assets/brand/ais-logo-192.png" sizes="192x192">
<link rel="apple-touch-icon" href="/assets/brand/ais-logo-192.png">
%(scholar)s<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500;1,600&family=Source+Serif+4:ital,opsz,wght@0,8..60,300;0,8..60,400;0,8..60,500;0,8..60,600;1,8..60,300;1,8..60,400;1,8..60,500;1,8..60,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v=%(v)s">
<script src="/assets/theme.js?v=%(v)s"></script>
<script src="/assets/nav.js?v=%(v)s" defer></script>
<script src="/assets/subscribe.js?v=%(v)s" defer></script>
<script src="/assets/analytics.js?v=%(av)s" defer></script>
%(head_extra)s</head>
<body%(tw)s>
<header class="site%(hc)s">
  <div class="utility">
    <div class="uleft"><a class="ulogo" href="https://aiinsocietyhub.com/" title="AI in Society"><img src="/assets/brand/ais-logo-96.png" alt="AI in Society logo" width="30" height="30"></a>
    <a class="ubar" href="https://aiinsocietyhub.com/" data-subscribe>Subscribe</a></div>
    <div class="uright">
      <span class="ubar">Global Edition</span>
      <button id="theme-toggle" title="Toggle theme">Ἠώς</button>
      <a class="donate-top" href="/donate/">Donate</a>
    </div>
  </div>
  <div class="brandwrap">
    <a class="brand" href="%(brandhref)s">AI <span class="brand-mid">IN</span> SOCIETY</a>
    <div class="obs-name"><a href="/">GAID Observatory</a></div>
  </div>
  <nav class="top" aria-label="Main"><ul>%(nav)s</ul>%(menus)s</nav>
</header>
%(intro)s<main class="%(mc)s"%(pf)s>
%(body)s
</main>
<footer class="site"><div class="wrap">
  <p>GAID Observatory · Data: <a href="%(doi)s">%(gaid_name)s, wave 2, version 1, Harvard Dataverse</a> ·
  <a href="/cite/">How to cite</a> · <a href="/api/">API</a> · <a href="/all/">All pages</a> ·
  part of <a href="https://aiinsocietyhub.com/">AI in Society</a>.</p>
</div>
<a class="foot-banner" href="https://aiinsocietyhub.com/" aria-label="AI in Society"><img src="/assets/brand/ais-wordmark-white.svg" alt="AI in Society" width="442" height="103"></a>
</footer>
%(scripts)s
</body>
</html>
''' % dict(title=e(title), desc=desc, url=e(url), site=SITE, img=img, img_alt=e(img_alt), scholar=records, v=VERSION, av=_own_version('analytics.js'),
                 robots='index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1' if index else 'noindex, follow', kind=kind,
                 dates='<meta property="article:published_time" content="%s">\n<meta property="article:modified_time" content="%s">\n' % (date, date) if date else '', head_extra=head_extra,
           tw=' class="typewriter"' if typewriter else '', nav=nav, body=body, doi=DOI, scripts=scripts,
           gaid_name='GAID dataset' if 'Global AI Dataset (GAID)' in body else 'Global AI Dataset (GAID)',
           pf=' data-pagefind-body' if search_body else '', menus=MENUS, mc=main_class,
           intro=('<script src="/assets/intro.js?v=%s"></script>\n' % _own_version('intro.js')) if path == '/' else '',
           hc='' if path == '/' else ' compact',
           brandhref='https://aiinsocietyhub.com/' if path == '/' else '/')   # D50: once compact, the whole title links to the Observatory home   # D44: every page except the home page opens with the compact header
    out = os.path.join(SITE_DIR, path.strip('/'), 'index.html') if path.endswith('/') else os.path.join(SITE_DIR, path.strip('/'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(doc)
    return url


def card(iid, extra_q=None, href=None, label=None):
    d = IND[iid]
    yrs = d['years']
    yr = '%d' % yrs[0] if yrs[0] == yrs[1] else '%d to %d' % tuple(yrs)
    return ('<a class="ccard" href="%s"><div class="thumb">%s<span class="ph-label">%s</span></div>'
            '<div class="cbody"><p class="cq">%s</p><p class="cmeta">%s<br>%s · %d countries · %s</p></div></a>'
            % (href or '/grapher/%s/' % d['slug'], thumb_img(iid), e(label or d['domain_label']), e(extra_q or d['question']), e(d['title']),
               e(d['source']['name']), d['countries'], yr))


def apa_source(sid):
    s = src.loc[sid]
    url = s.Source_URL if isinstance(s.Source_URL, str) else ''
    return '%s (%s). <i>%s</i> [Data set]. %s' % (e(pt.source_name(smart(s.Source))), e(str(s.Source_Year)), e(smart(s.Dataset)),
                                                 '<a href="%s">%s</a>' % (e(url), e(url)) if url else '')


# D56: line icons of the topic article frame
def icon(d, fill=False):
    return ('<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false" %s><path d="%s"/></svg>'
            % ('fill="currentColor"' if fill else 'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"', d))
I_LIST = icon('M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01')
I_FOLD = icon('M15 5l-7 7 7 7')
I_QUOTE = icon('M5 7h5v5c0 3-1.6 5-4.4 6l-.6-1.6c1.5-.7 2.3-1.8 2.4-3.4H5zM14 7h5v5c0 3-1.6 5-4.4 6l-.6-1.6c1.5-.7 2.3-1.8 2.4-3.4H14z', True)
I_SHARE = icon('M13.5 5l7 6.5-7 6.5v-4c-4.8 0-7.8 1.3-10 4.6.6-5 3.4-9 10-9.4z')
I_PRINT = icon('M7 8V4h10v4M7 17H4V8.5h16V17h-3M7 13.5h10V20H7z')
I_CLOCK = icon('M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17zM12 7.5V12l3 2')
I_BOOK = icon('M5 17.5V6.5A2.5 2.5 0 0 1 7.5 4H19v16H7.5A2.5 2.5 0 0 1 5 17.5zM5 17.5A2.5 2.5 0 0 1 7.5 15H19')

# D56, D70: the finalised topic articles, one file per domain in registry/topic_articles. "#" marks the title, "##" a
# heading, "###" a subheading and *asterisks* italics; every other line is one paragraph. The wording is final, so a page
# shows each text exactly as the file holds it.
ARTICLE_IDS = ['measures', 'findings', 'limits', 'references']


def article_line(t):
    t = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', e(t))
    return re.sub(r'https?://[^\s<]*[^\s<.,)]', lambda m: '<a href="%s">%s</a>' % (m[0], m[0]), t)


def article_parts(dom):
    """The title of the article and its four parts, as (id, heading, HTML)."""
    title, parts = '', []
    for line in open(os.path.join(ROOT, 'registry', 'topic_articles', dom + '.md'), encoding='utf-8').read().split('\n'):
        if line.startswith('### '):
            parts[-1][1].append('<h3>%s</h3>' % article_line(line[4:]))
        elif line.startswith('## '):
            parts.append((line[3:], []))
        elif line.startswith('# '):
            title = line[2:]
        elif line:
            parts[-1][1].append('<p>%s</p>' % article_line(line))
    assert title == DOMAIN_LABEL[dom] and len(parts) == 4 and parts[3][0] == 'References', dom
    return [(i, h, '\n'.join(html)) for i, (h, html) in zip(ARTICLE_IDS, parts)]


# The bibliographic record of each topic article. Title, date and DOI are typed here once; the Google Scholar tags,
# the JSON-LD record, the citation on the page and the BibTeX file all read them from here.
#   title: the title of the article (without one, the name of the domain)
#   date:  first publication date as YYYY-MM-DD (without one, PUB_YEAR, and the page shows no publication date)
#   doi:   the DOI of the article, for example 10.5281/zenodo.123 (without one, no DOI is shown)
ARTICLES = {
    'adoption': {'title': 'Adoption of artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25779474'},
    'composite_indices': {'title': 'Composite indices of AI preparedness, innovation and the digital economy across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25779561'},
    'compute_infrastructure': {'title': 'Compute infrastructure for artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25779724'},
    'data_governance': {'title': 'Data governance and personal data protection across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25779838'},
    'digital_foundations': {'title': 'Internet access and internet speed across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25779918'},
    'energy_environment': {'title': 'Electricity demand and clean electricity across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780029'},
    'inclusion': {'title': 'Gender gaps in internet use and mobile phone ownership across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780187'},
    'international_cooperation': {'title': 'International cooperation on artificial intelligence', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780308'},
    'investment': {'title': 'Investment in artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780440'},
    'labour': {'title': 'Artificial intelligence and the labour market across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780549'},
    'military_ai': {'title': 'Positions of states on military artificial intelligence', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780602'},
    'models_benchmarks': {'title': 'Artificial intelligence models and benchmarks across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780653'},
    'open_source_developers': {'title': 'Open source software and developers across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780713'},
    'patents': {'title': 'Patents for artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780757'},
    'policy_regulation': {'title': 'Policy and regulation of artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25780831'},
    'public_opinion': {'title': 'Public opinion on artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25781012'},
    'public_sector_ai': {'title': 'Artificial intelligence in the public sector across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25781111'},
    'research': {'title': 'Research on artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25781176'},
    'responsible_ai': {'title': 'Responsible artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25781430'},
    'semiconductors_supply_chain': {'title': 'Semiconductors and the semiconductor supply chain across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25781491'},
    'talent_education': {'title': 'Talent and education for artificial intelligence across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25781543'},
    'trade': {'title': 'Trade in digital goods and services across countries', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25781635'},
}
# The methodology: one record on Zenodo, as for the articles (without a DOI, no DOI is shown)
METHODOLOGY = {'title': 'GAID Observatory: How indicators are selected', 'version': '1', 'date': '2026-12-30', 'doi': '10.5281/zenodo.25784851'}
ORCID = 'https://orcid.org/0000-0002-0267-3925'


def article_record(dom):
    a = ARTICLES.get(dom, {})
    r = dict(title=a.get('title') or DOMAIN_LABEL[dom], date=a.get('date') or '', doi=a.get('doi') or '', path='/topics/%s/' % dom)
    r['url'] = SITE + r['path']
    r['year'] = r['date'][:4] or PUB_YEAR
    r['link'] = 'https://doi.org/' + r['doi'] if r['doi'] else r['url']
    return r


def long_date(iso):
    """2027-01-03 as 3 January 2027."""
    d = datetime.date.fromisoformat(iso)
    return '%d %s' % (d.day, d.strftime('%B %Y'))


# D61. The hidden schema.org record of every authored page. It names Jason Hung with his ORCID, so that a database can
# tell him from other people of the same name.
AUTHOR = {'@type': 'Person', '@id': ORCID, 'name': 'Jason Hung', 'givenName': 'Jason', 'familyName': 'Hung',
          'identifier': {'@type': 'PropertyValue', 'propertyID': 'ORCID', 'value': ORCID}}
PUBLISHER = {'@type': 'Organization', 'name': 'GAID Observatory, AI in Society', 'url': SITE + '/'}
DATASET_NAME = 'Global AI Dataset (GAID) dataset w2 v1, 1946–2026'
# a pointer to the dataset, typed CreativeWork: only the Data page describes the dataset itself (type Dataset)
DATASET_REF = {'@type': 'CreativeWork', '@id': DOI, 'name': DATASET_NAME, 'author': {'@type': 'Person', '@id': ORCID, 'name': 'Jason Hung'}, 'url': DOI}


def ld_script(ld):
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(dict({'@context': 'https://schema.org'}, **ld), ensure_ascii=False).replace('</', '<\\/')


def work_record(kind, title, url, date=None, link=None, based_on=None, **more):
    return dict({'@type': kind, '@id': link or url, 'headline': title, 'name': title, 'author': AUTHOR, 'publisher': PUBLISHER,
                 'datePublished': date or PUB_YEAR, 'inLanguage': 'en-GB', 'isAccessibleForFree': True, 'url': url,
                 'mainEntityOfPage': url, 'isBasedOn': based_on or DATASET_REF}, **more)


def first_sentence(markup):
    """The first sentence of an approved article without its citation, as the description of the page in search results."""
    t = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<p[^>]*>(.*?)</p>', markup, re.S)[1]))
    m = re.match(r'(.+?) \(Hung, 2026\)\.(?=\s|$)', re.sub(r'\s+', ' ', t).strip())
    assert m, t[:80]
    return m[1] + '.'


def article_head(r):
    """Google Scholar tags and a schema.org record with the ORCID of the author."""
    more = {'identifier': {'@type': 'PropertyValue', 'propertyID': 'DOI', 'value': r['doi']}} if r['doi'] else {}
    extra = '<meta name="citation_doi" content="%s">\n' % e(r['doi']) if r['doi'] else ''
    extra += ld_script(work_record('ScholarlyArticle', r['title'], r['url'], r['date'], r['link'], **more))
    return scholar_tags(r['title'], r['url'], extra, r['date'])


# ── chart pages ────────────────────────────────────────────────────
PAIRS_OF = {i: [p for p in pairs.to_dict('records') if i in (p['x_indicator'], p['y_indicator'])] for i in ORDER}
for iid in ORDER:
    d = IND[iid]
    slug = d['slug']
    path = '/grapher/%s/' % slug
    o0 = d['options'][0]
    s = d['source']
    lg = d['licence']['group']
    subtitle = d['subtitle']
    know = ['<li>%s. The <a href="/methodology/">methodology page</a> explains how the GAID Observatory estimates each country’s share of global AI activity.</li>' % e(d['coverage'])]
    if not o0.get('note') and d['notes'].get('m0'):
        know.append('<li>Some values have a short remark, such as the sample size of a survey, the range of an estimate or the year of an edition. Point at a value on the chart to read the remark.</li>')
    if d['status_list']:
        know.append('<li>“Not listed” means that a country is not on the list of the source. A list can be incomplete, and more countries may join later, so “Not listed” does not mean that a country refused to join.</li>')
    if d['rank']:
        know.append('<li>The values are ranks, and rank 1 is the highest position.</li>')
    if len(d['options']) > 1:
        names = ['“%s”' % x for x in d['dims']]
        know.append('<li>Use the %s %s above the chart to see more data from the same source.</li>'
                    % ('menu' if len(names) == 1 else 'menus', e(' and '.join(names))))
    know.append('<li>The chart shows the values that the source published. The GAID Observatory does not estimate missing values and does not calculate totals for regions or for the world.</li>')
    yrs = d['years']
    details = [('Unit', e(pt.shown_unit(d['unit']))),
               ('Years', '%d to %d' % tuple(yrs) if yrs[0] != yrs[1] else str(yrs[0])),
               ('Countries and territories', str(d['countries'])),
               ('Kind of source', e(s['kind'])),
               ('Topic', '<a href="/topics/%s/">%s</a>' % (d['domain'], e(d['domain_label']))),
               ('Dataset', 'GAID wave 2, version 1, released on 3 December 2026')]
    sources_html = ('<dl><dt>Source</dt><dd>%s</dd><dt>Dataset</dt><dd>%s</dd><dt>Link</dt><dd>%s</dd><dt>Licence</dt><dd>%s</dd></dl>'
                    '<h3 class="lbl" style="margin-top:1.2rem">About the source</h3>%s'
                    '<p><a href="/sources/%s/">All charts from this source</a></p>') % (
        e(s['name']), e(s['dataset']), web_link(s['url']), licence_text(s['id']), source_text(s['id']), s['id'])
    bib = ('@misc{hung_%s,\n  author = {Hung, Jason},\n  title = {%s},\n  year = {%s},\n  howpublished = {Interactive chart, GAID Observatory, AI in Society},\n'
           '  url = {%s%s},\n  note = {Data: %s. GAID dataset w2 v1, doi:10.7910/DVN/CO99MB}\n}\n') % (
        slug.replace('-', '_')[:40], bib_text(d['title']), PUB_YEAR, SITE, path, bib_text(s['data_line']))
    os.makedirs(os.path.join(SITE_DIR, 'grapher', slug), exist_ok=True)
    open(os.path.join(SITE_DIR, 'grapher', slug, 'citation.bib'), 'w', encoding='utf-8').write(bib)
    related = []
    for k, p in enumerate(PAIRS_OF[iid]):
        other = p['y_indicator'] if p['x_indicator'] == iid else p['x_indicator']
        related.append(card(other, extra_q=p['question'], href='%s?tab=scatter&pair=%d' % (path, k), label='Scatter plot'))
    for r in d['related']:
        if len(related) >= 6:
            break
        related.append(card(r))
    # approved form (design/CITATION_AND_CREDIT.md, Section 3); the address follows once, after the retrieval date
    cite_text = 'Hung, J. (%s). <i>%s</i> [Interactive chart]. GAID Observatory, AI in Society.' % (PUB_YEAR, e(d['title']))
    body = '''<div class="chart-head">
<p class="crumbs"><a href="/topics/">Topics</a> › %(section)s<a href="/topics/%(domain)s/">%(dlabel)s</a></p>
<h1>%(title)s</h1>
<p class="author-line">Jason Hung</p>
<p class="subtitle">%(subtitle)s</p>
<p class="question">%(question)s</p>
</div>
<div id="grapher" data-slug="%(slug)s" data-site="%(site)s"><noscript><p>This interactive chart needs JavaScript. The text below describes the data, and the <a href="%(doi)s">Global AI Dataset (GAID)</a> has the values.</p></noscript></div>
<div class="below">
<section><h2>What you should know about this data</h2><div class="divider"></div><ul>%(know)s</ul></section>
<section><h2>Data details</h2><div class="divider"></div><dl>%(details)s</dl></section>
<section><h2>Source of the data</h2><div class="divider"></div>%(sources)s</section>
<section><h2>How to cite this chart</h2><div class="divider"></div>
<div class="cite-box" id="cite-chart">%(cite)s Retrieved <span class="retrieved"></span>, from %(site)s/grapher/%(slug)s</div>
<div class="cite-box">%(datacite)s</div>
<p><button class="btn small" data-copy="cite-chart">Copy citation</button> <a class="btn small" href="%(path)scitation.bib" download>BibTeX</a></p>
<p class="note">Please cite both the chart and the source of the data.</p>
</section>
<section><h2>Related charts</h2><div class="divider"></div><div class="cards">%(related)s</div></section>
<section class="refs"><h2>References</h2><div class="divider"></div><p>%(apa)s</p><p>%(gaid)s</p></section>
</div>''' % dict(section='' if d['section'] == d['domain_label'] else e(d['section']) + ' › ', domain=d['domain'], dlabel=e(d['domain_label']), title=e(d['title']),
                 subtitle=e(subtitle), question=e(d['question']), slug=slug, site=SITE, doi=DOI, know=''.join(know),
                 details=''.join('<dt>%s</dt><dd>%s</dd>' % x for x in details), sources=sources_html, cite=cite_text,
                 datacite=e(d['data_citation']), path=path, related=''.join(related),
                 apa=apa_source(s['id']), gaid=DATASET_CITATION_HTML)
    # D42: the chart's scripts and data start downloading with the page head, all in parallel
    pre = ''.join('<link rel="preload" href="%s?v=%s" as="fetch" crossorigin="anonymous">\n' % (u, VERSION) for u in
                  ('/data/indicators/%s.json' % slug, '/data/countries.json', '/assets/vendor/world.json', '/data/scatter_pairs.json'))
    pre += '<link rel="preload" href="/assets/vendor/d3.min.js?v=%s" as="script">\n<link rel="preload" href="/assets/chart.js?v=%s" as="script">\n' % (VERSION, VERSION)
    page(path, '%s | GAID Observatory' % d['title'], pt.one_introduction(body), desc=whole_sentences(d['question'] + ' ' + d['subtitle']), active='Topics',
         trail=(('Topics', '/topics/'), (DOMAIN_LABEL[d['domain']], '/topics/%s/' % d['domain']), (d['title'], '')),
         scholar=scholar_tags(d['title'], SITE + path, ld_script(work_record(
             'CreativeWork', d['title'], SITE + path, genre='Interactive chart', description=d['question'],
             image='%s/previews/%s.png' % (SITE, slug),
             based_on=[DATASET_REF, dict({'@type': 'CreativeWork', 'name': s['dataset'], 'creator': {'@type': 'Organization', 'name': s['name']}},
                                         **({'url': s['url']} if s['url'] else {}))]))), head_extra=pre,
         image=(d['slug'], 'Chart: %s. Data source: %s (%s).' % (d['title'], d['source']['name'], d['source']['year'])),
         scripts='<script src="/assets/vendor/d3.min.js?v=%s"></script>\n<script src="/assets/chart.js?v=%s"></script>\n<script src="/assets/page.js?v=%s"></script>' % (VERSION, VERSION, VERSION))

# ── Excel files for licence groups 1 to 3 ──────────────────────────
for iid in ORDER:
    d = IND[iid]
    if d['licence']['group'] > 3:
        continue
    wbk = openpyxl.Workbook()
    ws = wbk.active; ws.title = 'Data'
    ws.append(['Entity', 'Code', 'Year'] + d['dims'] + ['Value', 'Unit', 'Metric (GAID)'])
    for o in d['options']:
        for iso, pts in sorted(d['series'][o['key']].items()):
            for y, v in pts:
                ws.append([NAMES.get(iso, iso), iso, y] + [o['dims'].get(k, '') for k in d['dims']] + [v, o['unit'], o['metric']])
    m = wbk.create_sheet('About')
    for k, v in [('Title', d['title']), ('Question', d['question']), ('Definition', d['subtitle']), ('Citation', d['citation']),
                 ('Data citation', d['data_citation']), ('Licence', d['licence']['statement']), ('Coverage', d['coverage']),
                 ('GAID dataset', d['dataset_citation'])]:
        m.append([k, v])
    wbk.save(os.path.join(SITE_DIR, 'api', 'v1', 'indicators', d['slug'] + '.xlsx'))

# ── topic pages ────────────────────────────────────────────────────
for dom, ids in DOMAIN_IDS.items():
    lab = DOMAIN_LABEL[dom]
    path = '/topics/%s/' % dom
    qs = ''.join('<li><a href="/grapher/%s/">%s</a></li>' % (IND[i]['slug'], e(IND[i]['question'])) for i in ids)
    cards = ''.join(card(i) for i in ids)
    sp = [p for p in pairs.to_dict('records') if IND[p['x_indicator']]['domain'] == dom or IND[p['y_indicator']]['domain'] == dom]
    spc = ''
    for p in sp:
        host = p['x_indicator'] if IND[p['x_indicator']]['domain'] == dom else p['y_indicator']
        k = PAIRS_OF[host].index(p)
        spc += card(p['y_indicator'] if host == p['x_indicator'] else p['x_indicator'], extra_q=p['question'],
                    href='/grapher/%s/?tab=scatter&pair=%d' % (IND[host]['slug'], k), label='Scatter plot')
    rel = [x for x in SECTIONS[SECTION_OF[dom]] if x != dom]
    reld = ''.join('<li><a href="/topics/%s/">%s</a></li>' % (x, e(DOMAIN_LABEL[x])) for x in rel) or '<li>No other domain in this section.</li>'
    rec = article_record(dom)
    cite = 'Hung, J. (%s). <i>%s</i> [Topic page]. GAID Observatory, AI in Society. %s' % (rec['year'], e(rec['title']), rec['link'])
    os.makedirs(os.path.join(SITE_DIR, 'topics', dom), exist_ok=True)
    open(os.path.join(SITE_DIR, 'topics', dom, 'citation.bib'), 'w', encoding='utf-8').write(
        '@misc{hung_topic_%s,\n  author = {Hung, Jason},\n  title = {%s},\n  year = {%s},\n  howpublished = {Topic page, GAID Observatory, AI in Society},\n%s  url = {%s}\n}\n'
        % (dom, bib_text(rec['title']), rec['year'], '  doi = {%s},\n' % rec['doi'] if rec['doi'] else '', rec['url']))
    text = article_parts(dom)
    parts = [(a, b, c, 'prose') for a, b, c in text[:3]]
    parts += [('questions', 'Key questions', '<ul class="ind-list">%s</ul>' % qs, ''),
              ('charts', 'All charts in this domain', '<div class="cards">%s</div>' % cards, 'tp-wide')]
    if spc:
        parts.append(('scatter-plots', 'Scatter plots', '<div class="cards">%s</div>' % spc, 'tp-wide'))
    parts += [('related', 'Related domains', '<ul class="ind-list">%s</ul>' % reld, ''),
              ('cite', 'How to cite this page', '<div class="cite-box" id="cite-topic">%s</div><p><button class="btn small" data-copy="cite-topic">Copy citation</button> <a class="btn small" href="%scitation.bib" download>BibTeX</a></p>' % (cite, path), ''),
              text[3] + ('refs',)]
    toc = ''.join('<li><a href="#%s" data-t="%s"><span>%s</span></a></li>' % (a, e(b), e(b)) for a, b, _, _ in parts)
    secs = '\n'.join('<section class="tp-sec %s" id="%s"><h2>%s</h2>%s</section>' % (k, a, e(b), c) for a, b, c, k in parts)
    date = '<span class="tp-date">%s%s</span>' % (I_CLOCK, long_date(rec['date'])) if rec['date'] else ''
    body = '''<div class="tp-bar" id="tp-bar" data-pagefind-ignore inert><div class="tp-bar-in">
<button class="tp-tool tp-bar-list" type="button" aria-controls="tp-toc" aria-expanded="false" aria-label="In this article" title="In this article">%(i_list)s</button>
<a class="tp-bar-title" href="#article">%(title)s</a>
<span class="tp-said" role="status"></span>
<a class="tp-tool" href="#cite" aria-label="Cite this article" title="Cite this article">%(i_quote)s</a>
<button class="tp-tool" type="button" id="tp-share" aria-label="Share this article" title="Share this article">%(i_share)s</button>
<button class="tp-tool" type="button" id="tp-print" aria-label="Print this article" title="Print this article">%(i_print)s</button>
</div></div>
<div class="tp-band"><p class="crumbs"><a href="/">Home</a> › <a href="/topics/">Topics</a> › %(sec)s</p></div>
<article class="tp-sheet" id="article">
<header class="page-title tp-head"><h1>%(title)s</h1>
<p class="author-line">By Jason Hung</p>
<p class="tp-meta">%(date)s<a href="#cite">%(i_book)sCite this article</a></p></header>
<div class="tp-grid">
<div class="tp-side" data-pagefind-ignore><nav class="tp-toc" id="tp-toc" aria-label="In this article">
<button class="tp-toc-head" type="button" aria-controls="tp-toc-list" aria-expanded="true">%(i_list)s<span>In this article</span>%(i_fold)s</button>
<ol id="tp-toc-list">%(toc)s</ol></nav></div>
<div class="tp-text">
%(secs)s
</div></div></article>''' % dict(sec=e(SECTION_OF[dom]), title=e(rec['title']), toc=toc, secs=secs, i_list=I_LIST, i_fold=I_FOLD, i_quote=I_QUOTE,
                                  i_share=I_SHARE, i_print=I_PRINT, date=date, i_book=I_BOOK)
    page(path, '%s | GAID Observatory' % rec['title'], body, desc=first_sentence(text[0][2]), kind='article', date=rec['date'] or None,
         trail=(('Topics', '/topics/'), (lab, '')),
         active='Topics', scholar=article_head(rec), main_class='topic',
         scripts='<script src="/assets/page.js?v=%s"></script>\n<script src="/assets/topic.js?v=%s"></script>' % (VERSION, VERSION))

# topics index
blocks = ''
for sec, doms in SECTIONS.items():
    cards = ''.join('<a class="ccard" href="/topics/%s/"><div class="thumb">%s<span class="ph-label">%s</span></div>'
                    '<div class="cbody"><p class="cq">%s</p><p class="cmeta">%d charts</p></div></a>' % (x, thumb_img(x), e(sec), e(DOMAIN_LABEL[x]), len(DOMAIN_IDS[x]))
                    for x in doms)
    blocks += '<h2 class="sec-title">%s</h2><div class="divider"></div><div class="domain-grid">%s</div>' % (e(sec), cards)
page('/topics/', 'Topics | GAID Observatory', '<div class="page-title"><h1>Topics</h1><p class="lede">The GAID Observatory groups its 87 charts into 22 topics and six sections.</p></div>' + blocks,
     desc='The 22 topics of the GAID Observatory include AI adoption, investment, semiconductors and military AI. Each topic page has an article and charts with data for countries and territories.', active='Topics')

# ── country pages ──────────────────────────────────────────────────
def spark_svg(pts):
    if len(pts) < 2:
        return ''
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, hh = 90, 22
    def X(x): return 2 + (w - 4) * ((x - x0) / (x1 - x0) if x1 > x0 else 0.5)
    def Y(y): return hh - 3 - (hh - 6) * ((y - y0) / (y1 - y0) if y1 > y0 else 0.5)
    d = 'M' + 'L'.join('%.1f,%.1f' % (X(a), Y(b)) for a, b in pts)
    return '<svg width="%d" height="%d" aria-hidden="true" style="vertical-align:middle;margin-left:.6rem"><path d="%s" fill="none" stroke="currentColor" stroke-width="1.3" opacity=".7"/></svg>' % (w, hh, d)


country_counts = {}
# D85. The description of a country page in search results names up to four subjects with data for that country, in this order.
SUBJECTS = [('adoption', 'the use of AI'), ('investment', 'investment in AI'), ('research', 'AI research'), ('patents', 'AI patents'),
            ('policy_regulation', 'AI policy'), ('labour', 'jobs'), ('compute_infrastructure', 'computers for AI'), ('open_source_developers', 'software developers'),
            ('trade', 'digital trade'), ('digital_foundations', 'internet access'), ('energy_environment', 'electricity'), ('talent_education', 'digital skills'),
            ('data_governance', 'data protection'), ('composite_indices', 'readiness for AI'), ('semiconductors_supply_chain', 'trade in chips'),
            ('international_cooperation', 'international agreements on AI'), ('inclusion', 'gender gaps in internet use'), ('public_sector_ai', 'AI in government'),
            ('military_ai', 'military AI'), ('responsible_ai', 'responsible AI'), ('public_opinion', 'public opinion on AI'), ('models_benchmarks', 'AI models')]
assert {a for a, _ in SUBJECTS} == set(DOMAIN_LABEL), 'a topic has no words for the country descriptions'
WITH_THE = re.compile(r'(Islands|Islands \(Malvinas\)|Republic|Territory|Territories|States|Kingdom|Emirates)$|^(Bahamas|Comoros|DR Congo|Gambia|Isle of Man|Maldives|Netherlands|Philippines|Vatican)$')


def country_description(iso, n, doms):
    who = ('the ' if WITH_THE.search(SHOWN[iso]) else '') + SHOWN[iso]
    subj = [t for d_, t in SUBJECTS if d_ in doms][:4]
    listed = subj[0] if len(subj) == 1 else ', '.join(subj[:-1]) + ' and ' + subj[-1]
    count = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][n - 1] if n < 10 else str(n)
    return 'The page shows data on artificial intelligence (AI) for %s from %s %s%s %s. Each indicator links to a chart that compares countries.' % (
        who, count, 'indicator' if n == 1 else 'indicators', ', including data on' if len(doms) > 4 else ' on', listed)


ROW_WARN = {}       # D76: warning at one value on a country page, by (country, indicator)
GLOBE_VALS = {}   # D40: the same values, years and ranks as the country pages, kept for the home-page globe
for iso in COUNTRIES:
    with_data, without = {}, []
    for iid in ORDER:
        d = IND[iid]; o = d['options'][0]; pts = sorted(d['series']['m0'].get(iso, []))
        cl = cat_labels(o)
        if not pts:
            if o['type'] == 'Binary':
                with_data.setdefault(d['domain'], []).append((iid, 'Not listed', '', ''))
            else:
                without.append(iid)
            continue
        cnt = {}
        for q in d['series']['m0'].values():
            for yy, _ in q:
                cnt[yy] = cnt.get(yy, 0) + 1
        ref = max(yy for yy in cnt if cnt[yy] >= 0.5 * max(cnt.values()))
        before = [p_ for p_ in pts if p_[0] <= ref]
        y, v = before[-1] if before else pts[-1]
        if cl is not None:
            if o['type'] == 'Binary':
                first = min(p[0] for p in pts if p[1] == 1) if any(p[1] == 1 for p in pts) else None
                txt = 'Listed (%d)' % first if first else 'Not listed'
            else:
                txt = '%s (%d)' % (cl.get(v, sig3(v)), y)
            with_data.setdefault(d['domain'], []).append((iid, txt, '', ''))
            GLOBE_VALS.setdefault(iso, {})[iid] = {'t': txt}
            continue
        vals = [(i, dict((a, b) for a, b in p)[y]) for i, p in d['series']['m0'].items() if y in dict((a, b) for a, b in p)]
        vals.sort(key=lambda t: t[1], reverse=o['type'] != 'Rank')
        pos = [i for i, _ in vals].index(iso) + 1
        posn = '' if o['type'] == 'Rank' else '%s of %d countries with data' % (ordinal(pos), len(vals))
        with_data.setdefault(d['domain'], []).append((iid, '%s (%d)' % (fmt(v, o), y), posn, spark_svg(pts)))
        warn = pt.warning(iid, o.get('dims'), d['series']['m0'])
        if warn and warn[:2] == (iso, y):
            ROW_WARN[iso, iid] = '<p class="row-warn"><b>Warning:</b> %s</p>' % e(warn[2])
        GLOBE_VALS.setdefault(iso, {})[iid] = {'v': fmt(v, o), 'y': y, 'p': posn if o['type'] != 'Rank' else '', 's': [[a_, round(b_, 6)] for a_, b_ in pts]}
    n = sum(1 for dom in with_data for r in with_data[dom] if r[1] != 'Not listed')
    country_counts[iso] = n
    rows = ''
    for sec, doms in SECTIONS.items():
        for dom in doms:
            if dom not in with_data:
                continue
            rows += '<h2 class="lbl" style="margin:1.6rem 0 1em;font-family:inherit;color:inherit">%s</h2>' % e(DOMAIN_LABEL[dom])
            for iid, txt, posn, sv in with_data[dom]:
                d = IND[iid]
                rows += ('<div class="country-row"><div><a href="/grapher/%s/?country=%s">%s</a><small>%s · %s</small></div>'
                         '<div class="v">%s%s<small>%s</small></div>%s</div>') % (d['slug'], iso, e(d['title']), e(d['source']['name']), e(pt.shown_unit(d['unit'])),
                                                                                e(txt), sv, e(posn), ROW_WARN.get((iso, iid), ''))
    nod = ''.join('<li><a href="/grapher/%s/">%s</a></li>' % (IND[i]['slug'], e(IND[i]['title'])) for i in without)
    reg_, inc_ = wb.region.get(iso), wb.income.get(iso)
    body = ('<div class="page-title"><p class="crumbs"><a href="/country/">Countries</a></p><h1>%s</h1>'
            '<p class="lede">%s%s · Data for %d of the 87 indicators</p></div>%s'
            '<h2 class="sec-title">Indicators without data</h2><div class="divider"></div><ul class="ind-list">%s</ul>'
            '<p class="note">The year of each value is in brackets. For a list of countries, such as the members of an international agreement, “Listed” means that the country is on the list and “Not listed” means that the country is not on the list. The page of each chart describes the source of the data and the licence.</p>') % (
        e(SHOWN[iso]), e(reg_ or 'Region not classified'), (' · ' + e(inc_)) if isinstance(inc_, str) else '', n, rows, nod or '<li>All 87 indicators have data.</li>')
    page('/country/%s/' % iso, '%s: AI data from %d %s | GAID Observatory' % (SHOWN[iso], n, 'indicator' if n == 1 else 'indicators'), pt.one_introduction(body),
         desc=country_description(iso, n, [dom for dom in with_data if any(r[1] != 'Not listed' for r in with_data[dom])]), active='Countries',
         trail=(('Countries', '/country/'), (SHOWN[iso], '')), about={'@type': 'Place', 'name': SHOWN[iso], 'identifier': iso})

# ── globe data (D40): one headline figure per section, the first listed indicator with data for the country ──
GLOBE_PICKS = [('Frontier capability', ['W2-031', 'W2-074', 'W2-072']),
               ('Research and innovation', ['W2-089', 'W2-087', 'W2-088']),
               ('People and use', ['W2-002', 'W2-003', 'W2-069', 'W2-084']),
               ('Governance', ['W2-017', 'W2-039', 'W2-037']),
               ('Digital economy', ['W2-043', 'W2-040', 'W2-082']),
               ('Composite indices', ['W2-048', 'W2-049'])]
GLOBE_STATUS = None   # W2-015 left out: the data file does not say which code (0, 50, 100) is which strategy status
globe = {}
for iso in COUNTRIES:
    gv = GLOBE_VALS.get(iso, {}); cards = []
    for sec, ids in GLOBE_PICKS:
        iid = next((i for i in ids if i in gv and 'v' in gv[i]), None)
        if iid:
            cards.append(dict(gv[iid], sec=sec, t=IND[iid]['title'], u=pt.shown_unit(IND[iid]['unit']), g=IND[iid]['slug']))
    st = gv.get(GLOBE_STATUS, {}).get('t') if GLOBE_STATUS else None
    globe[iso] = {'n': SHOWN[iso], 'r': wb.region.get(iso) or '', 'i': wb.income.get(iso) if isinstance(wb.income.get(iso), str) else '',
                  'k': country_counts[iso], 'c': cards, 'st': st}
json.dump(globe, open(os.path.join(SITE_DIR, 'data', 'globe.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

clist = ''.join('<div class="country-row"><div><a href="/country/%s/">%s</a><small>%s</small></div><div class="v">%d indicators</div></div>'
                % (i, e(SHOWN[i]), e(wb.region.get(i) or ''), country_counts[i]) for i in COUNTRIES)
page('/country/', 'Countries | GAID Observatory', '<div class="page-title"><h1>Countries and territories</h1><p class="lede">Choose a country or territory to see all its data. The number shows how many of the 87 indicators have data.</p></div><div class="prose" style="max-width:none">%s</div>' % clist,
     desc='Data on artificial intelligence (AI) for %d countries and territories. Each country page shows the data of up to 87 indicators from the Global AI Dataset (GAID).' % len(COUNTRIES), active='Countries')

# ── source pages ───────────────────────────────────────────────────
SIDS = sorted({IND[i]['source']['id'] for i in ORDER}, key=lambda x: src.loc[x].Source)
# The description of each source page for search engines and link previews. The wording for the source is in
# registry/source_page_descriptions.json; the charts, countries and years come from the data. Sources whose
# name is on several pages also have their own page title there. The text on the page itself does not change.
SOURCE_PAGE = json.load(open(os.path.join(ROOT, 'registry', 'source_page_descriptions.json'), encoding='utf-8'))
assert set(SIDS) == set(SOURCE_PAGE), set(SIDS) ^ set(SOURCE_PAGE)


def source_description(sid):
    charts = [IND[i] for i in ORDER if IND[i]['source']['id'] == sid]
    names = ['“%s”' % c['title'] for c in charts[:3]]
    listed = names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]
    uses = 'The GAID Observatory uses ' + SOURCE_PAGE[sid]['uses']
    if len(charts) == 1:
        y0, y1 = charts[0]['years']
        return '%s in the chart %s. The chart has data for %s countries and territories %s.' % (
            uses, listed, charts[0]['countries'], 'in %s' % y1 if y0 == y1 else 'from %s to %s' % (y0, y1))
    number = {2: 'two', 3: 'three', 5: 'five', 8: 'eight'}[len(charts)]
    return '%s in %s charts, %s %s.' % (uses, number, 'which are' if len(charts) <= 3 else 'including', listed)


for sid in SIDS:
    s = src.loc[sid]; d = DISPLAY[sid]
    name, dset = pt.source_name(d.get('name') or smart(s.Source)), d.get('dataset') or smart(s.Dataset)
    inds = ''.join('<li><a href="/grapher/%s/">%s</a></li>' % (IND[i]['slug'], e(IND[i]['title'])) for i in ORDER if IND[i]['source']['id'] == sid)
    url = d.get('link') or (s.Source_URL if isinstance(s.Source_URL, str) else '')
    body = ('<div class="page-title"><p class="crumbs">Sources</p><h1>%s</h1><p class="lede">%s</p></div><div class="prose">'
            '<dl class="below"><dt>Link</dt><dd>%s</dd><dt>Licence</dt><dd>%s</dd>'
            '<dt>Kind of source</dt><dd>%s</dd><dt>Number of values in the Global AI Dataset (GAID)</dt><dd>%s</dd></dl><h2 class="sec-title">About the source</h2><div class="divider"></div>%s'
            '<h2 class="sec-title">Charts from this source</h2><div class="divider"></div><ul class="ind-list">%s</ul>'
            '<h2 class="sec-title">Reference</h2><div class="divider"></div><div class="refs"><p>%s</p></div></div>') % (
        e(name), e(dset), web_link(url), licence_text(sid), e(pt.kind(s.Source_Kind, sid)), '{:,}'.format(int(s.Rows)),
        source_text(sid), inds, apa_source(sid))
    page('/sources/%s/' % sid, '%s | GAID Observatory' % SOURCE_PAGE[sid].get('title', name), pt.one_introduction(body),
         desc=source_description(sid), active='Data', trail=(('Sources', '/sources/'), (name, '')))

page('/sources/', 'Sources | GAID Observatory', '<div class="page-title"><h1>Sources</h1><p class="lede">The sources of the indicators shown on the GAID Observatory, with their licences.</p></div><div class="prose" style="max-width:none">%s</div>' % ''.join(
    '<div class="country-row"><div><a href="/sources/%s/">%s</a><small>%s</small></div><div class="v">%s</div></div>' % (
        x, e(pt.source_name(DISPLAY[x].get('name') or smart(src.loc[x].Source))), e(DISPLAY[x].get('dataset') or smart(src.loc[x].Dataset)),
        e(DISPLAY[x]['licence'][0].upper() + DISPLAY[x]['licence'][1:])) for x in SIDS),
     desc='The GAID Observatory uses %d sources for its 87 charts on artificial intelligence (AI), including the World Bank, Eurostat and Epoch AI. The page lists every source and its licence.' % len(SIDS), active='Data')

# ── methodology ────────────────────────────────────────────────────
mtext = open(os.path.join(ROOT, 'methodology', 'METHODOLOGY_indicator_selection.md'), encoding='utf-8').read()
mhtml = markdown.markdown(mtext, extensions=['tables', 'toc'])
mhtml = mhtml.replace('<table>', '<div class="table-scroll" tabindex="0"><table>').replace('</table>', '</table></div>')
mtitle = METHODOLOGY['title']
METHODOLOGY_LINK = 'https://doi.org/' + METHODOLOGY['doi']
mhtml = re.sub(r'<h1[^>]*>.*?</h1>', '', mhtml, count=1)
# the References section goes to the end of the page, after the citation, as on the chart and topic pages
mhtml, mrefs = mhtml.split('<h2 id="references">References</h2>')
page('/methodology/', '%s | GAID Observatory' % mtitle,
     '<div class="page-title"><h1>%s</h1><p class="author-line">Jason Hung</p></div><div class="prose methodology">%s'
     '<h2>How to cite</h2><div class="cite-box" id="cite-methodology">Hung, J. (%s). <i>%s</i> (Version 1). GAID Observatory, AI in Society. %s</div>'
     '<p><button class="btn small" data-copy="cite-methodology">Copy citation</button> <a class="btn small" href="/methodology/citation.bib" download>BibTeX</a></p>'
     '<section class="refs"><h2 id="references">References</h2>%s</section></div>' % (
         e(mtitle), mhtml, PUB_YEAR, e(mtitle), METHODOLOGY_LINK, mrefs),
     desc='The report explains how 87 indicators on artificial intelligence (AI) were selected from the Global AI Dataset (GAID). A table gives the source of each indicator, the number of countries and territories and the years with data.',
     active='Methodology', scholar=scholar_tags(mtitle, SITE + '/methodology/', '<meta name="citation_doi" content="%s">\n' % METHODOLOGY['doi'] + ld_script(work_record(
         'Report', mtitle, SITE + '/methodology/', METHODOLOGY['date'], METHODOLOGY_LINK, version='1',
         identifier={'@type': 'PropertyValue', 'propertyID': 'DOI', 'value': METHODOLOGY['doi']})), METHODOLOGY['date']),
     scripts='<script src="/assets/page.js?v=%s"></script>' % VERSION)
# the Copy citation button and the BibTeX file of every citation box (design/CITATION_AND_CREDIT.md, Section 3)
open(os.path.join(SITE_DIR, 'methodology', 'citation.bib'), 'w', encoding='utf-8').write(
    '@misc{hung_observatory_methodology,\n  author = {Hung, Jason},\n  title = {%s},\n  year = {%s},\n'
    '  howpublished = {Version 1, GAID Observatory, AI in Society},\n  doi = {%s},\n  url = {%s/methodology/}\n}\n' % (bib_text(mtitle), PUB_YEAR, METHODOLOGY['doi'], SITE))

# ── download and API ───────────────────────────────────────────────
n_open = sum(1 for i in ORDER if IND[i]['licence']['group'] <= 3)
ex = IND[ORDER[1]]['slug']
api_body = '''<div class="page-title"><h1>API</h1><p class="lede">An application programming interface (API) is a set of web addresses from which a computer program can load data. Harvard Dataverse has an API for the full Global AI Dataset (GAID), and the GAID Observatory has an API for the 87 indicators on this site. Both are free.</p></div>
<div class="prose">
<h2>1. The full GAID dataset</h2><div class="divider"></div>
<p>The API of Harvard Dataverse works without a key and gives complete files from the record of the dataset (<a href="%(doi)s">doi:10.7910/DVN/CO99MB</a>). The first file is a package of 68 MB with all 24,622 metrics, and the second file is the codebook.</p>
<pre class="code">https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/CO99MB
https://dataverse.harvard.edu/api/access/datafile/14506924   (gaid_w2_v1.zip)
https://dataverse.harvard.edu/api/access/datafile/14506925   (CODEBOOK_w2_v1.pdf)</pre>
<h2>2. The 87 indicators on the GAID Observatory</h2><div class="divider"></div>
<p>The GAID Observatory API gives the data of each chart as a file. A user needs no key, no registration and no payment.</p>
<table class="data"><thead><tr><th>Address</th><th>Returns</th></tr></thead><tbody>
<tr><td><code>/api/v1/indicators.json</code></td><td>The list of the 87 indicators, with the title, question, topic, unit, source, licence and years of each</td></tr>
<tr><td><code>/api/v1/indicators/&lt;slug&gt;.json</code></td><td>One indicator: the description, the menus of the chart and, where the licence of the source allows it, every value</td></tr>
<tr><td><code>/api/v1/indicators/&lt;slug&gt;.csv</code></td><td>The values of one indicator as a CSV file, where the licence of the source allows it</td></tr>
<tr><td><code>/api/v1/indicators/&lt;slug&gt;.xlsx</code></td><td>The values of one indicator as an Excel workbook, where the licence of the source allows it</td></tr>
<tr><td><code>/api/v1/countries/&lt;ISO3&gt;.json</code></td><td>One country: the latest value of each indicator, where the licence of the source allows it</td></tr>
</tbody></table>
<p>Example:</p>
<pre class="code">curl %(site)s/api/v1/indicators/%(ex)s.csv
python3 -c "import pandas as pd; print(pd.read_csv('%(site)s/api/v1/indicators/%(ex)s.csv', comment='#').head())"</pre>
<h2>Licence limits</h2><div class="divider"></div>
<p>The GAID Observatory API gives values for the %(nopen)d indicators whose sources allow other websites to offer the data as files. For the other %(nclosed)d indicators, the API gives the description, the link to the source and the citation, but no values. The values of the %(nclosed)d indicators are available from the sources and in the full GAID dataset, under the terms of each source. The licence of the GAID dataset is CC BY-NC 4.0.</p>
<h2>Citation</h2><div class="divider"></div>
<p>Each file includes the citation of the chart. Please cite the chart, the original source and the GAID dataset:</p><div class="cite-box">%(gaid)s</div>
</div>''' % dict(doi=DOI, site=SITE, ex=ex, nopen=n_open, nclosed=87 - n_open, gaid=DATASET_CITATION_HTML)
page('/api/', 'API | GAID Observatory', api_body,
     desc='The free application programming interface (API) of the GAID Observatory lets a computer program load data on artificial intelligence (AI) by country as JSON, CSV and Excel files.', active='Data')
page('/download/', 'Data | GAID Observatory', '''<div class="page-title"><h1>Data</h1><p class="lede">Every chart on this site comes from one dataset: the Global AI Dataset (GAID), wave 2, version 1.</p></div>
<div class="prose"><h2>The full dataset</h2><div class="divider"></div>
<p>The complete package on Harvard Dataverse includes all values in one file (as CSV and as Parquet), a list of all metrics, a list of all sources, the codebook and the code.</p>
<p><a class="cta-link" href="%s">Download the full GAID dataset from Harvard Dataverse</a></p>
<div class="cite-box">%s</div>
<h2>One indicator</h2><div class="divider"></div><p>Every chart has a Download button with the data of that chart, where the source’s licence allows it, and an image of the chart.</p>
<h2>For computer programs</h2><div class="divider"></div><p>The <a href="/api/">page on the application programming interface (API)</a> lists the web addresses from which a computer program can load the data.</p>
<h2>Sources</h2><div class="divider"></div><ul class="ind-list">%s</ul></div>''' % (
    DOI, DATASET_CITATION_HTML, ''.join('<li><a href="/sources/%s/">%s</a></li>' % (x, e(pt.source_name(DISPLAY[x].get('name') or smart(src.loc[x].Source)))) for x in SIDS)),
     desc='Download the Global AI Dataset (GAID), wave 2, version 1, from Harvard Dataverse. The dataset has 4,833,438 values from 126 sources for 250 countries and territories.', active='Data',
     # D61: the record of the dataset itself, as registered under its DOI. No Google Scholar tags here: this page is not an authored work.
     scholar=ld_script({'@type': 'Dataset', '@id': DOI, 'name': DATASET_NAME, 'alternateName': 'GAID',
                        'description': 'The Global AI Dataset (GAID) dataset wave 2, version 1, records 4,833,438 values for 24,622 metrics from 126 sources, covering 250 countries and territories from 1946 to 2026.',
                        'creator': AUTHOR, 'publisher': {'@type': 'Organization', 'name': 'Harvard Dataverse', 'url': 'https://dataverse.harvard.edu/'},
                        'identifier': DOI, 'url': DOI, 'sameAs': DOI, 'version': '1', 'datePublished': '2026-12-03', 'temporalCoverage': '1946/2026',
                        'license': 'https://creativecommons.org/licenses/by-nc/4.0/', 'isAccessibleForFree': True}))

def _used_for(k):
    if k.startswith('D-'):
        return 'Topic: ' + DOMAIN_LABEL[k[2:]]
    if k == 'R-south_asia':
        return 'Countries menu: South Asia'
    return 'Chart: ' + IND[k]['question']
IMAGE_CREDITS = ''.join('<li>%s <a href="%s">%s</a> (%s; %s)</li>' % (
    e(_used_for(k)), e(r['commons_url']), e(urllib.parse.unquote(r['commons_url'].rsplit('/', 1)[1]).replace('_', ' ')),
    e(r['author']), 'CC0' if 'cc' in r['licence_template'] else 'public domain')
    for k, r in sorted(IMAGES.items(), key=lambda kv: (not kv[0].startswith('D-'), kv[0])))

# ── about, cite ──────────────
page('/about/', 'About | GAID Observatory', '''<div class="page-title"><h1>About</h1></div><div class="prose">
<p>The GAID Observatory presents 87 indicators on artificial intelligence (AI) for countries and territories worldwide, selected from the Global AI Dataset (GAID) wave 2, version 1, by the method set out on the <a href="/methodology/">methodology page</a>. Each indicator answers one question about AI, and each chart offers the breakdowns that the source publishes.</p>
<p>The Observatory and the GAID dataset are the work of Jason Hung (ORCID <a href="https://orcid.org/0000-0002-0267-3925">0000-0002-0267-3925</a>). The Observatory is part of <a href="https://aiinsocietyhub.com/">AI in Society</a>.</p>
<h2>Image credits</h2><div class="divider"></div><p>The photographs on the cards come from Wikimedia Commons. Each is in the public domain or released under CC0, so none requires a credit; each is listed here with its Commons page.</p>
<ul class="img-credits">%s</ul>
<h2>The globe on the home page</h2><div class="divider"></div><p>The globe is drawn in the browser from NASA imagery, all in the public domain, and from Natural Earth country shapes, also in the public domain. Daylight and night fall where they are at the moment of viewing.</p>
<ul class="img-credits"><li>Daytime surface: NASA Blue Marble, <a href="https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg">Whole world - land and oceans.jpg</a> (NASA Visible Earth; public domain)</li>
<li>Night lights: NASA, <a href="https://commons.wikimedia.org/wiki/File:The_earth_at_night.jpg">The earth at night.jpg</a> (NASA Earth Observatory; public domain)</li>
<li>Clouds: taken from NASA Blue Marble, <a href="https://commons.wikimedia.org/wiki/File:Land_ocean_ice_cloud_hires.jpg">Land ocean ice cloud hires.jpg</a> (public domain)</li>
<li>Country shapes and water: <a href="https://www.naturalearthdata.com/">Natural Earth</a> 1:50m admin-0 countries (public domain)</li>
<li>3-D drawing: <a href="https://threejs.org/">three.js</a> (MIT licence)</li></ul></div>''' % IMAGE_CREDITS,
     desc='The GAID Observatory is the work of Jason Hung and presents 87 indicators on artificial intelligence (AI) from the Global AI Dataset (GAID). The page also gives the image credits.', active='About')
page('/cite/', 'How to cite | GAID Observatory', '''<div class="page-title"><h1>How to cite</h1></div><div class="prose">
<h2>A chart</h2><div class="divider"></div><p>Each chart page gives its citation, with a Copy button and a BibTeX file. The form is:</p>
<div class="cite-box">Hung, J. (%(y)s). <i>Title of the chart</i> [Interactive chart]. GAID Observatory, AI in Society. Retrieved day month year, from %(site)s/grapher/&lt;slug&gt;</div>
<p>Please also cite the original source, named under each chart.</p>
<h2>A topic page</h2><div class="divider"></div><div class="cite-box">Hung, J. (%(y)s). <i>Name of the domain</i> [Topic page]. GAID Observatory, AI in Society. %(site)s/topics/&lt;domain&gt;</div>
<h2>The methodology</h2><div class="divider"></div><div class="cite-box">Hung, J. (%(y)s). <i>GAID Observatory: How indicators are selected</i> (Version 1). GAID Observatory, AI in Society. %(mdoi)s</div>
<h2>The Global AI Dataset (GAID)</h2><div class="divider"></div><div class="cite-box">%(gaid)s</div></div>''' % dict(y=PUB_YEAR, site=SITE, gaid=DATASET_CITATION_HTML, mdoi=METHODOLOGY_LINK),
     desc='The page gives the citation of a chart, a topic article and the methodology of the GAID Observatory, and the citation of the Global AI Dataset (GAID).', active='About')

# ── donate (D37, D38) ─────────────────────────────────
# Text on the left, the donation form on the right, as on Our World in Data. The visitor picks a frequency and an amount
# and goes straight to the payment page on Open Collective, where Open Source Europe receives the money (D54, D55).
# DONATE_OPEN stays False until Open Source Europe approves the project: while False there are no links and the Donate
# button is inactive. Set DONATE_OPEN to True and rebuild to switch on every link and show the amounts in euros,
# the currency of the Open Collective page.
DONATE_OPEN = False
DONATE_PAGE = 'https://opencollective.com/global-ai-dataset-gaid-project'
DONATE_CURRENCY = {'code': 'EUR', 'symbol': '€'} if DONATE_OPEN else {'code': 'USD', 'symbol': '$'}
# D39: three frequencies, annual first and selected; each has five amounts plus Other (the donor enters the amount on the payment page)
DONATE_FREQS = [('annually', 'Annually', ' a year'), ('monthly', 'Monthly', ' a month'), ('once', 'One-time', '')]
DONATE_FREQ_DEFAULT = 'annually'
DONATE_AMOUNTS = {'annually': [50, 100, 250, 500, 1000], 'monthly': [5, 10, 25, 50, 100], 'once': [5, 10, 25, 50, 100]}
DONATE_DEFAULT = {'annually': 100, 'monthly': 10, 'once': 10}
_oc_interval = {'annually': 'interval=year', 'monthly': 'interval=month', 'once': ''}
def donate_link(freq, amount):
    query = '&'.join(x for x in (_oc_interval[freq], '' if amount == 'other' else 'amount=%d' % amount) if x)
    return DONATE_PAGE + ('/donate' if amount == 'other' else '/donate/profile') + ('?' + query if query else '')
DONATE_LINKS = {f: {a: donate_link(f, a) if DONATE_OPEN else '' for a in DONATE_AMOUNTS[f] + ['other']} for f, _, _ in DONATE_FREQS}
_dconf = json.dumps({'cur': DONATE_CURRENCY, 'amounts': DONATE_AMOUNTS, 'def': DONATE_DEFAULT,
                     'suffix': {f: x for f, _, x in DONATE_FREQS},
                     'links': {f: {str(k): v for k, v in m.items()} for f, m in DONATE_LINKS.items()}})
_fd = DONATE_FREQ_DEFAULT
_amt_btns = ''.join('<label class="dn-amt"><input type="radio" name="dn-amount" value="%d"%s><span>%s%s</span></label>'
                    % (a, ' checked' if a == DONATE_DEFAULT[_fd] else '', DONATE_CURRENCY['symbol'], '{:,}'.format(a)) for a in DONATE_AMOUNTS[_fd])
_freq_btns = ''.join('<label><input type="radio" name="dn-freq" value="%s"%s><span>%s</span></label>' % (f, ' checked' if f == _fd else '', t) for f, t, _ in DONATE_FREQS)
DONATE_BAR = '' if DONATE_OPEN else ('<div class="beta-bar" role="note">This GAID Observatory is launching in the beta phase. '
                                        'During the beta phase, the donation link is not activated yet.</div>\n')
donate_body = DONATE_BAR + """<div class="donate-page">
<div class="dn-intro">
<h1 class="dn-title">Donate to support the GAID Observatory</h1>
<p class="dn-lede">The GAID Observatory is free to use, with no advertising and no paywall. The GAID Observatory is built, run and managed voluntarily. Donations help cover the operational costs and scale-up work in the long term.</p>
</div>
<form class="dn-form" id="dn-form" aria-label="Donation">
<fieldset class="dn-freq"><legend>How often</legend>
%(freqs)s
</fieldset>
<fieldset class="dn-amounts"><legend>Amount (%(code)s)</legend>
<div class="dn-grid">%(btns)s<label class="dn-amt dn-other"><input type="radio" name="dn-amount" value="other"><span>Other</span></label></div>
<p class="dn-note" id="dn-other-note" hidden>You enter the amount on the payment page.</p>
</fieldset>
<button type="submit" class="dn-submit" id="dn-submit">Donate</button>
<p class="dn-fine" id="dn-fine">Regular donations can be cancelled at any time.</p>
</form>
<div class="dn-text">
<p>Every chart, country profile and dataset on this site is open to everyone, under the terms of each original source. Donations pay for the costs of running the Observatory: web hosting, updates of the Global AI Dataset (GAID) and the addition of new indicators.</p>
<p>The GAID Observatory is not a registered charity, so donations are not tax-deductible.</p>
<h2>Other ways to support the Observatory</h2>
<p>Citing the Observatory and the GAID dataset in your work also supports this initiative. The <a href="/cite/">How to cite</a> page gives the citation for each chart, topic page and the dataset.</p>
</div>
</div>""" % dict(code=DONATE_CURRENCY['code'], btns=_amt_btns, freqs=_freq_btns)
donate_js = """<script>(function(){var C=%s,f=document.getElementById('dn-form'),b=document.getElementById('dn-submit'),n=document.getElementById('dn-other-note'),fine=document.getElementById('dn-fine'),grid=f.querySelector('.dn-grid'),last=null;
function v(name){var x=f.querySelector('input[name="'+name+'"]:checked');return x?x.value:null;}
function fmt(a){return C.cur.symbol+Number(a).toLocaleString('en-GB');}
function amounts(fr){ /* the amount buttons follow the frequency; the default amount is chosen on each switch */
 var keep=v('dn-amount')==='other';
 grid.querySelectorAll('.dn-amt:not(.dn-other)').forEach(function(l){l.remove();});
 var o=grid.querySelector('.dn-other');
 C.amounts[fr].forEach(function(a){var l=document.createElement('label');l.className='dn-amt';l.innerHTML='<input type="radio" name="dn-amount" value="'+a+'"><span>'+fmt(a)+'</span>';grid.insertBefore(l,o);});
 if(!keep)f.querySelector('input[name="dn-amount"][value="'+C.def[fr]+'"]').checked=true;}
function link(){return (C.links[v('dn-freq')]||{})[v('dn-amount')]||'';}
function upd(){var fr=v('dn-freq');if(fr!==last){if(last!==null)amounts(fr);last=fr;}
 var a=v('dn-amount');n.hidden=a!=='other';fine.hidden=fr==='once';
 b.textContent=a==='other'?'Donate'+C.suffix[fr].replace(/^ a /,' every '):'Donate '+fmt(a)+C.suffix[fr];
 if(a==='other'&&fr==='once')b.textContent='Donate';
 var ok=!!link();b.disabled=!ok;b.title=ok?'':'The donation link is not activated yet.';}
f.addEventListener('change',upd);f.addEventListener('submit',function(ev){ev.preventDefault();var u=link();if(u)location.href=u;});upd();})();</script>""" % _dconf
page('/donate/', 'Donate | GAID Observatory', donate_body, scripts=donate_js,
     desc='Support the GAID Observatory, a free source of data on artificial intelligence for every country.')

# ── search, all pages, 404 ─────────────────────────────────────────
page('/search/', 'Search | GAID Observatory', '<div class="page-title"><h1>Search</h1><p class="lede">Search the 87 charts, 22 topics, countries and sources.</p></div><div id="search"></div>',
     head_extra='<link href="/pagefind/pagefind-ui.css" rel="stylesheet">', active='Search', search_body=False, index=False,
     scripts='<script src="/pagefind/pagefind-ui.js"></script><script>new PagefindUI({element:"#search",showSubResults:false,showImages:false,autofocus:true});'
             'var q=new URLSearchParams(location.search).get("q");if(q){setTimeout(function(){var i=document.querySelector("#search input");i.value=q;i.dispatchEvent(new Event("input"));},300);}</script>')
allp = '<h2 class="sec-title">Topics</h2><ul class="ind-list">%s</ul>' % ''.join('<li><a href="/topics/%s/">%s</a></li>' % (x, e(DOMAIN_LABEL[x])) for s_ in SECTIONS.values() for x in s_)
allp += '<h2 class="sec-title">Charts</h2><ul class="ind-list">%s</ul>' % ''.join('<li><a href="/grapher/%s/">%s</a></li>' % (IND[i]['slug'], e(IND[i]['title'])) for i in ORDER)
allp += '<h2 class="sec-title">Other</h2><ul class="ind-list"><li><a href="/methodology/">Methodology</a></li><li><a href="/country/">Countries</a></li><li><a href="/download/">Data</a></li><li><a href="/api/">API</a></li><li><a href="/cite/">How to cite</a></li><li><a href="/about/">About</a></li><li><a href="/donate/">Donate</a></li></ul>'
page('/all/', 'All pages | GAID Observatory', '<div class="page-title"><h1>All pages</h1></div><div class="prose">%s</div>' % allp,
     desc='The page lists the 22 topics and the 87 charts on artificial intelligence (AI) of the GAID Observatory, with links to the methodology, the countries and the data.', search_body=False)
page('/404.html', 'Page not found | GAID Observatory', index=False, body= '<div class="page-title"><h1>This page does not exist</h1><p class="lede">The link may be mistyped, or the page may have moved.</p></div>'
     '<form class="search-box" action="/search/"><input name="q" type="search" placeholder="Search the GAID Observatory" aria-label="Search"></form><p style="text-align:center"><a class="cta-link" href="/">Go to the home page</a></p>', search_body=False)

# ── home ───────────────────────────────────────────────────────────
n_src = len(SIDS)
featured = []
for sec, doms in SECTIONS.items():
    ids = [i for dd in doms for i in DOMAIN_IDS[dd] if 'line' in IND[i]['views']]
    ids = ids or [i for dd in doms for i in DOMAIN_IDS[dd]]
    featured.append(max(ids, key=lambda i: IND[i]['countries']))
blocks = ''
for sec, doms in SECTIONS.items():
    cards = ''.join('<a class="ccard" href="/topics/%s/"><div class="thumb">%s</div><div class="cbody"><p class="cq">%s</p><p class="cmeta">%d charts</p></div></a>'
                    % (x, thumb_img(x), e(DOMAIN_LABEL[x]), len(DOMAIN_IDS[x])) for x in doms)
    blocks += '<h3 class="lbl" style="margin:1.8rem 0 0.7rem">%s</h3><div class="domain-grid">%s</div>' % (e(sec), cards)
GLOBE_HERO = '''<section class="globe-hero" id="globe-hero" data-v="%s" aria-label="Interactive globe: choose a country to see its main GAID figures">
<canvas class="gh-canvas" aria-hidden="true"></canvas>
<a class="gh-home" href="#observatory">View GAID Observatory</a>
<div class="gh-loading" aria-hidden="true">Loading the globe…</div>
<div class="gh-find" role="search"><input class="gh-input" type="search" placeholder="Find a country or territory" aria-label="Find a country or territory" autocomplete="off" role="combobox" aria-controls="gh-list" aria-expanded="false"><ul class="gh-list" id="gh-list" role="listbox" hidden></ul></div>
<div class="gh-tip" hidden></div>
<aside class="gh-panel" hidden aria-live="polite"></aside>
<div class="gh-zoom"><button class="gh-zin" type="button" aria-label="Zoom in">+</button><button class="gh-zout" type="button" aria-label="Zoom out">−</button></div>
<p class="gh-hint">Drag to turn the globe. Point at a country to see its name; click it, or search for it, to see its data.</p>
<p class="gh-credit">Imagery: NASA (public domain). Daylight and night as at this moment.</p>
</section>''' % VERSION
home = GLOBE_HERO + '''<div class="page-title" id="observatory"><h1>GAID Observatory</h1>
<p class="lede">Data on artificial intelligence for every country: who builds it, who uses it, who governs it, and what it needs. Selected from the Global AI Dataset (GAID), wave 2.</p></div>
<form class="search-box" action="/search/"><input name="q" type="search" placeholder="Search for a chart, a topic or a country" aria-label="Search"></form>
<h2 class="sec-title">Featured charts</h2><div class="divider"></div><div class="cards">%s</div>
<h2 class="sec-title">Explore the domains</h2><div class="divider"></div>%s
<h2 class="sec-title">Method and data</h2><div class="divider"></div>
<p>How the indicators were chosen: <a class="cta-link" href="/methodology/">Methodology</a> &nbsp; The full dataset: <a class="cta-link" href="%s">GAID on Harvard Dataverse</a> &nbsp; <a class="cta-link" href="/api/">API</a></p>''' % (
    ''.join(card(i) for i in featured), blocks, DOI)
# D60. The name Google shows above a search result. It belongs on the home page only, once, and must match og:site_name and the heading.
# Without it Google may fall back to the name it holds for aiinsocietyhub.com.
SITE_NAME = json.dumps({'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'GAID Observatory',
                        'alternateName': ['GAID Observatory, AI in Society'], 'url': SITE + '/'}, ensure_ascii=False)
page('/', 'GAID Observatory | AI in Society', home, typewriter=True, search_body=False,
     desc='The GAID Observatory is a free website with 87 charts on artificial intelligence (AI) for %d countries and territories. The charts show data on the use of AI, investment, research and laws.' % len(COUNTRIES),
     scholar='<script type="application/ld+json">%s</script>\n' % SITE_NAME + ld_script(dict(PUBLISHER, logo=SITE + '/assets/brand/ais-logo-192.png')),
     head_extra=('<link rel="preload" href="/assets/globe/day_1k.webp?v=%(v)s" as="image" type="image/webp" crossorigin="anonymous" fetchpriority="high">\n'
                '<link rel="modulepreload" href="/assets/vendor/three/three.module.min.js">\n'
                '<link rel="modulepreload" href="/assets/globe.js?v=%(g)s">\n') % {'v': VERSION, 'g': _own_version('globe.js')},
     scripts='<script type="module" src="/assets/globe.js?v=%s"></script>' % _own_version('globe.js'))

# ── sitemap, robots ────────────────────────────────────────────────
urls = ['/', '/topics/', '/methodology/', '/country/', '/download/', '/api/', '/about/', '/cite/', '/donate/', '/all/', '/sources/']
urls += ['/topics/%s/' % x for x in DOMAIN_LABEL] + ['/grapher/%s/' % IND[i]['slug'] for i in ORDER]
urls += ['/country/%s/' % i for i in COUNTRIES] + ['/sources/%s/' % x for x in SIDS]
open(os.path.join(SITE_DIR, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n'
                                                      % ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, u, LAST_UPDATED) for u in urls))
# Server settings for the Apache-compatible host. Files asked for with a build version (?v=...) never change under that
# address, so browsers keep them; pages are checked on each visit. AI in Society loads the globe from this address and the
# data files are open to every site, so other sites may read them (Access-Control-Allow-Origin).
HTACCESS = '''Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html
AddDefaultCharset utf-8
AddType application/x-bibtex .bib
AddType application/vnd.openxmlformats-officedocument.spreadsheetml.sheet .xlsx
AddType image/webp .webp
AddType text/javascript .js .mjs

RewriteEngine On
RewriteCond %{HTTPS} !=on
RewriteCond %{HTTP:X-Forwarded-Proto} !=https
RewriteRule ^ https://observatory.aiinsocietyhub.com%{REQUEST_URI} [R=301,L]
RewriteRule ^(default\.php$|_speed(/|$)) - [R=404,L]
RewriteCond %{QUERY_STRING} (^|&)v=
RewriteRule ^(assets|data|grapher|country)/ - [E=VERSIONED:1]

<IfModule mod_headers.c>
Header set Access-Control-Allow-Origin "*"
Header set X-Content-Type-Options "nosniff"
Header set Referrer-Policy "strict-origin-when-cross-origin"
Header set Cache-Control "no-cache"
<FilesMatch "\\.(webp|png|svg|woff2|bib|xlsx|csv|pf_fragment|pf_index|pf_meta)$">
Header set Cache-Control "public, max-age=3600"
</FilesMatch>
Header set Cache-Control "public, max-age=31536000, immutable" env=VERSIONED
</IfModule>

<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css text/plain text/csv text/javascript application/javascript application/json application/xml image/svg+xml
</IfModule>
'''
open(os.path.join(SITE_DIR, '.htaccess'), 'w').write(HTACCESS)
open(os.path.join(SITE_DIR, INDEXNOW_KEY + '.txt'), 'w').write(INDEXNOW_KEY)
open(os.path.join(SITE_DIR, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % SITE)
print('pages written:', len(urls) + 3, '| countries', len(COUNTRIES), '| sources', len(SIDS), '| xlsx', n_open, '| featured', featured)
