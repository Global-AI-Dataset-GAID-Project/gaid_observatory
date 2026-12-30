"""GAID Observatory data build (design/BUILD_AND_OPERATIONS.md, Section 1).

Reads the GAID w2 v1 package and the registry, and writes:
  site/api/v1/indicators.json              list of the 87 indicators (metadata)
  site/api/v1/indicators/<slug>.json       one indicator: metadata, breakdowns, values
  site/api/v1/indicators/<slug>.csv        values, licence groups 1 to 3 only (D5, D24)
  site/api/v1/countries/<ISO3>.json        one country: latest value per indicator
  site/data/indicators/<slug>.json         full values for the chart pages (all groups)
  registry/indicators_w2v1_full.csv        the full registry (one row per indicator)
  registry/build_report.csv                views, licence and coverage per indicator
Every value written is checked against the master file before the build finishes.

Run: python3 -P code/build_data.py <path to the unzipped gaid_w2_v1 folder>
"""
import sys, os, re, json, csv, math, datetime
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from registry_spec import TITLES, RULES
import public_text as pt   # D75: units, menu entries, remarks and licence texts in plain words

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# D49: plain one-sentence chart definitions written for readers (replace the generic codebook definitions)
_sp = os.path.join(ROOT, 'registry', 'chart_subtitles.json')
SUBTITLES = json.load(open(_sp, encoding='utf-8')) if os.path.exists(_sp) else {}
PKG = sys.argv[1]
DS = os.path.join(PKG, 'GAID_w2_v1_dataset')
OUT = os.path.join(ROOT, 'site')
WAVE = 'GAID wave 2, version 1'
DOI = 'https://doi.org/10.7910/DVN/CO99MB'
DATASET_CITATION = 'Hung, J. (2026). Global AI Dataset (GAID) dataset w2 v1, 1946–2026 (Version 1) [Data set]. Harvard Dataverse. ' + DOI
SITE = 'https://observatory.aiinsocietyhub.com'

reg = pd.read_csv(os.path.join(ROOT, 'registry', 'indicators_w2v1.csv'))
dic = pd.read_csv(os.path.join(DS, 'metadata', 'gaid_w2_v1_metric_dictionary.csv'))
src = pd.read_csv(os.path.join(DS, 'gaid_w2_v1_sources.csv')).set_index('Source_ID')
with open(os.path.join(ROOT, 'registry', 'source_display.json'), encoding='utf-8') as f:
    DISPLAY = json.load(f)
legal = pd.read_csv(os.path.join(PKG, 'codebook', 'gaid_w2_v1_legal_review.csv')).set_index('Source_ID')
wb = pd.read_csv(os.path.join(ROOT, 'registry', 'inputs', 'wb_class.csv'))
wb['region'] = wb.region.str.strip(); wb['income'] = wb.income.str.strip()
wb = wb.set_index('ISO3')
weight = pd.read_csv(os.path.join(ROOT, 'registry', 'inputs', 'ai_activity_weight.csv')).set_index('ISO3').weight
pairs = pd.read_csv(os.path.join(ROOT, 'registry', 'scatter_pairs_w2v1.csv'))

DOMAIN_LABEL = dict(zip(reg.domain, reg.domain_label))
SECTIONS = {
 'Frontier capability': ['models_benchmarks', 'compute_infrastructure', 'semiconductors_supply_chain', 'energy_environment'],
 'Research and innovation': ['research', 'patents', 'open_source_developers', 'investment'],
 'People and use': ['adoption', 'public_opinion', 'labour', 'talent_education', 'inclusion'],
 'Governance': ['policy_regulation', 'data_governance', 'responsible_ai', 'military_ai', 'international_cooperation', 'public_sector_ai'],
 'Digital economy': ['digital_foundations', 'trade'],
 'Composite indices': ['composite_indices'],
}
SECTION_OF = {d: s for s, ds in SECTIONS.items() for d in ds}

def smart(t):
    """Curly quotes for display text (Jason Hung's rule): a mark after a space, line
    start or opening bracket opens; any other mark closes or is an apostrophe."""
    if not isinstance(t, str):
        return t
    t = re.sub(r'(^|[\s(\[{])"', '\\1“', t); t = t.replace('"', '”')
    t = re.sub(r"(^|[\s(\[{])'", '\\1‘', t); t = t.replace("'", '’')
    return t

def slugify(t):
    t = t.lower().replace('’', '').replace("'", '')
    t = re.sub(r'[^a-z0-9]+', '-', t).strip('-')
    return t

def match_pattern(pattern, name):
    """Registry metric names: '*' is a wildcard; every other character is literal."""
    if '*' not in pattern:
        return name == pattern
    parts = [re.escape(p) for p in pattern.split('*')]
    return re.fullmatch('.*'.join(parts), name) is not None

def tidy(label):
    label = label.strip().lstrip(':').strip()
    label = re.sub(r'^field: ', '', label)
    label = re.sub(r'^(by mode|by application): ', lambda m: m.group(1)[3:].capitalize() + ': ', label)
    return label[:1].upper() + label[1:]

# ---------------------------------------------------------------- load master rows
need = set(reg.Source_ID)
cols = ['Year', 'Country', 'ISO3', 'Metric', 'Value', 'Source_ID', 'Note']
tab = pq.read_table(os.path.join(DS, 'gaid_w2_v1_master.parquet'), columns=cols,
                    filters=[('Source_ID', 'in', sorted(need))])
m = tab.to_pandas()
m['Year'] = m.Year.astype(int)
names = m.groupby('ISO3').Country.first().to_dict()

used_slugs = set()
index, full_rows, report = [], [], []
country_latest = {}
check_failures = 0
checked = 0

os.makedirs(os.path.join(OUT, 'api', 'v1', 'indicators'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'api', 'v1', 'countries'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'data', 'indicators'), exist_ok=True)

for _, r in reg.iterrows():
    iid = r.indicator_id
    title = TITLES[iid]
    slug = slugify(title)
    assert slug not in used_slugs, slug
    used_slugs.add(slug)
    dsub = dic[dic.Source_ID == r.Source_ID]
    msub = m[m.Source_ID == r.Source_ID]
    heads = [n for n in dsub.Indicator if match_pattern(r.metric, n)]
    assert heads, (iid, r.metric)

    # breakdown options
    options = []          # list of dicts: key, metric, dims {dim: label}
    dims = []
    if iid in RULES:
        rx = re.compile(RULES[iid][0])
        for n in dsub.Indicator:
            mm = rx.match(n)
            if mm:
                options.append({'metric': n, 'dims': {k.replace('_', ' '): pt.menu(iid, tidy(v)) for k, v in mm.groupdict().items()}})
        dims = [k.replace('_', ' ') for k in rx.groupindex]
        names_in = {o['metric'] for o in options}
        for h in heads:
            assert h in names_in, (iid, 'headline not covered by rule', h)
    else:
        options = [{'metric': h, 'dims': {}} for h in heads]
    # headline: the registry metric (latest-ending if a wildcard matched several)
    if len(heads) > 1:
        last = {h: msub[msub.Metric == h].Year.max() for h in heads}
        head = sorted(heads, key=lambda h: (last[h], h))[-1]
    else:
        head = heads[0]
    # order options: headline first, then by name
    options.sort(key=lambda o: (o['metric'] != head, o['metric']))
    for i, o in enumerate(options):
        o['key'] = 'm%d' % i

    # values
    series = {}
    notes = {}
    for o in options:
        rows = msub[msub.Metric == o['metric']].dropna(subset=['Value'])
        s = {}
        for iso, g in rows.groupby('ISO3'):
            g = g.sort_values('Year')
            s[iso] = [[int(y), float(v)] for y, v in zip(g.Year, g.Value)]
        series[o['key']] = s
        nn = rows.Note.dropna().unique()
        o['note'] = pt.note(iid, smart(nn[0])) if len(nn) == 1 else None
        warn = pt.warning(iid, o.get('dims'), s)
        if warn: o['warning'] = warn[2]
        if len(nn) > 1:
            notes[o['key']] = {'%s|%d' % (a, y): smart(n) for a, y, n in zip(rows.ISO3, rows.Year, rows.Note) if isinstance(n, str)}
        drow = dsub[dsub.Indicator == o['metric']].iloc[0]
        raw_unit = drow.Unit if isinstance(drow.Unit, str) else ''
        o['unit'] = pt.unit(iid, raw_unit)
        if drow.Type == 'Categorical code':
            o['codes'] = pt.codes(raw_unit)   # what each code means; the charts read the codes from here
        o['type'] = drow.Type
        o['definition'] = smart(drow.Definition) if isinstance(drow.Definition, str) else ''

    hd = series[options[0]['key']]
    htype = options[0]['type']
    status = htype in ('Binary',) or htype == 'Categorical code'
    numeric = not status
    years_per_country = [len(v) for v in hd.values()]
    all_years = sorted({y for v in hd.values() for y, _ in v})
    n_countries = len(hd)
    is_rank = htype == 'Rank'
    vals = [x for v in hd.values() for _, x in v]
    views = ['table']
    if n_countries >= 10 or status:
        views.append('map')
    if numeric and max(years_per_country) >= 2:
        views += ['line', 'slope']
    if numeric:
        views.append('bar')
    pos = [x for x in vals if x > 0]
    log_ok = numeric and not is_rank and htype in ('Count', 'Currency', 'Quantity') and len(pos) == len(vals) and pos and max(pos) / min(pos) > 100
    # D33: a chart opens on the line graph whenever the line graph is offered
    opens = 'line' if 'line' in views else ('map' if 'map' in views else 'table')

    # default countries: top values in latest year, with a spread over regions
    latest = {iso: v[-1] for iso, v in hd.items()}
    defaults = []
    if numeric:
        # rank countries in the latest year that has at least half of the widest year's coverage
        cnt = {}
        for v in hd.values():
            for y, _ in v:
                cnt[y] = cnt.get(y, 0) + 1
        ref_year = max(y for y in cnt if cnt[y] >= 0.5 * max(cnt.values()))
        at_ref = {iso: x for iso, v in hd.items() for y, x in v if y == ref_year}
        ascending = is_rank or 'female-to-male' in head
        order = sorted(at_ref, key=lambda i: at_ref[i], reverse=not ascending)
        regions_seen = set()
        for iso in order:
            if len(defaults) >= 4:
                break
            defaults.append(iso); regions_seen.add(wb.region.get(iso))
        for iso in order:
            if len(defaults) >= 6:
                break
            reg_ = wb.region.get(iso)
            if iso not in defaults and reg_ not in regions_seen:
                defaults.append(iso); regions_seen.add(reg_)

    # coverage statement
    cov_w = sum(weight.get(i, 0) for i in hd)
    inc = {wb.income.get(i) for i in hd}
    missing_inc = [x for x in ['Low income', 'Lower middle income', 'Upper middle income', 'High income'] if x not in inc]
    cov = pt.coverage(n_countries, round(cov_w * 100), missing_inc, htype == 'Binary',
                      r.source_kind.startswith('Survey, opt-in'), all_years[-1] if all_years else None)

    # source, licence, citation
    s_ = src.loc[r.Source_ID]
    lg = int(legal.loc[r.Source_ID, 'Group'])
    shown = DISPLAY[r.Source_ID]   # D75: plain names, link and licence text of each source
    s_name = pt.source_name(shown.get('name') or smart(s_.Source))   # curly marks in all text shown to readers
    s_dataset = shown.get('dataset') or smart(s_.Dataset)
    s_url = shown.get('link') or s_.Source_URL
    lic = pt.licence_line(lg, shown['licence'], s_name)
    url = '%s/grapher/%s' % (SITE, slug)
    data_line = '%s (%s), %s' % (s_name, s_.Source_Year, s_dataset)
    citation = 'Hung, J. (2026). %s [Interactive chart]. GAID Observatory, AI in Society. %s' % (title, url)
    data_cite = 'Data: %s, processed by the GAID Observatory from %s' % (data_line, DATASET_CITATION)

    related = [x for x in reg[(reg.domain == r.domain) & (reg.indicator_id != iid)].indicator_id]
    related += [x for x in reg[(reg.Source_ID == r.Source_ID) & (reg.domain != r.domain)].indicator_id]
    related += [x for x in reg[reg.domain.map(SECTION_OF) == SECTION_OF[r.domain]].indicator_id if x != iid]
    seen = []
    for x in related:
        if x not in seen:
            seen.append(x)
    related = seen[:6]
    sp = pairs[(pairs.x_indicator == iid) | (pairs.y_indicator == iid)][['pair_id', 'x_indicator', 'y_indicator', 'question']].to_dict('records')

    meta = {
        'id': iid, 'slug': slug, 'title': title, 'question': r.question,
        'domain': r.domain, 'domain_label': r.domain_label, 'section': SECTION_OF[r.domain],
        'subtitle': SUBTITLES.get(iid) or (options[0]['definition'] or options[0]['metric']),   # D49: plain one-sentence definitions
        'unit': options[0]['unit'], 'type': htype, 'status_list': status, 'rank': is_rank,
        'views': views, 'opens_on': opens, 'log_allowed': bool(log_ok),
        'years': [all_years[0], all_years[-1]] if all_years else None,
        'countries': n_countries, 'coverage': cov,
        'source': {'id': r.Source_ID, 'name': s_name, 'year': str(s_.Source_Year), 'dataset': s_dataset,
                   'url': s_url, 'kind': pt.kind(r.source_kind, r.indicator_id), 'data_line': data_line},
        'licence': {'group': lg, 'label': shown['licence'], 'text': shown['licence_text'], 'link': shown.get('licence_link', ''),
                    'statement': lic, 'download': lg <= 3},
        'citation': citation, 'data_citation': data_cite, 'dataset_citation': DATASET_CITATION,
        'wave': WAVE, 'doi': DOI,
        'dims': dims,
        'options': [{k: o[k] for k in ('key', 'metric', 'dims', 'unit', 'type', 'note', 'warning', 'codes') if k in o} for o in options],
        'default_countries': defaults, 'related': related, 'scatter_pairs': sp,
    }
    # D42: the site file stores each distinct note once (note_text) and points to it by number, because the
    # same long note is often repeated for every country and year (up to 1.8 MB of a 2 MB file before)
    note_text, nidx = [], {}
    def _ni(t):
        if t not in nidx: nidx[t] = len(note_text); note_text.append(t)
        return nidx[t]
    site_notes = {}
    for k, v in notes.items():
        plain = {kk: pt.note(iid, t) for kk, t in v.items()}
        plain = {kk: _ni(t) for kk, t in plain.items() if t}
        if plain:
            site_notes[k] = plain
    for o in options:
        warn = pt.warning(iid, o.get('dims'), series[o['key']])
        if warn:
            at, own = '%s|%d' % warn[:2], site_notes.setdefault(o['key'], {})
            own[at] = _ni(' '.join(x for x in (note_text[own[at]] if at in own else '', warn[3]) if x))
    full = dict(meta, series=series, notes=site_notes, note_text=note_text, names={i: names.get(i, i) for k in series for i in series[k]})
    with open(os.path.join(OUT, 'data', 'indicators', slug + '.json'), 'w') as f:
        json.dump(full, f, ensure_ascii=False, separators=(',', ':'))
    api = dict(meta)
    if lg <= 3:
        api['series'] = series
        api['notes'] = notes
        api['names'] = full['names']
        with open(os.path.join(OUT, 'api', 'v1', 'indicators', slug + '.csv'), 'w', newline='') as f:
            f.write('# %s\n# %s\n# %s\n' % (citation, data_cite, lic))
            w = csv.writer(f)
            w.writerow(['Entity', 'Code', 'Year'] + [o['metric'] for o in options])
            keys = sorted({(i, y) for k in series for i, v in series[k].items() for y, _ in v})
            look = {k: {(i, y): x for i, v in series[k].items() for y, x in v} for k in series}
            for i, y in keys:
                w.writerow([names.get(i, i), i, y] + ['' if (i, y) not in look[o['key']] else repr(look[o['key']][(i, y)]) for o in options])
    else:
        api['values'] = 'The licence of the source does not allow the GAID Observatory to pass on the values. The values are available from the source (%s) and in the GAID dataset (%s).' % (s_url, DOI)
    with open(os.path.join(OUT, 'api', 'v1', 'indicators', slug + '.json'), 'w') as f:
        json.dump(api, f, ensure_ascii=False, separators=(',', ':'))

    # check every value against the master file
    for o in options:
        ref = msub[msub.Metric == o['metric']].dropna(subset=['Value'])
        refd = {(a, int(y)): float(v) for a, y, v in zip(ref.ISO3, ref.Year, ref.Value)}
        got = {(i, y): x for i, v in series[o['key']].items() for y, x in v}
        checked += len(got)
        if got != refd:
            check_failures += 1
            print('CHECK FAILED', iid, o['metric'])

    for iso, (y, v) in latest.items():
        # D24: the API serves values for licence groups 1 to 3 only
        country_latest.setdefault(iso, []).append({'id': iid, 'slug': slug, 'year': y, 'value': v if lg <= 3 else None,
                                                   'licence_group': lg})

    index.append({k: meta[k] for k in ('id', 'slug', 'title', 'question', 'domain', 'domain_label', 'section', 'unit', 'type',
                                       'status_list', 'views', 'years', 'countries', 'licence', 'source', 'default_countries',
                                       'citation', 'data_citation')})
    full_rows.append({'indicator_id': iid, 'slug': slug, 'title': title, 'domain': r.domain, 'headline_metric': head,
                      'breakdown_dimensions': '; '.join(dims), 'n_options': len(options), 'unit': meta['unit'], 'type': htype,
                      'views': ' '.join(views), 'opens_on': opens, 'log_allowed': log_ok, 'licence_group': lg,
                      'default_countries': ' '.join(defaults), 'coverage': cov})
    report.append({'indicator_id': iid, 'slug': slug, 'countries': n_countries, 'years': '%s-%s' % tuple(meta['years']) if meta['years'] else '',
                   'options': len(options), 'views': ' '.join(views), 'licence_group': lg})

with open(os.path.join(OUT, 'api', 'v1', 'indicators.json'), 'w') as f:
    json.dump({'wave': WAVE, 'doi': DOI, 'dataset_citation': DATASET_CITATION, 'built': datetime.date.today().isoformat(), 'indicators': index}, f, ensure_ascii=False, indent=1)
for iso, items in country_latest.items():
    with open(os.path.join(OUT, 'api', 'v1', 'countries', iso + '.json'), 'w') as f:
        json.dump({'iso3': iso, 'name': names.get(iso, iso), 'region': wb.region.get(iso), 'income': wb.income.get(iso),
                   'dataset_citation': DATASET_CITATION, 'doi': DOI, 'indicators': items}, f, ensure_ascii=False, separators=(',', ':'))
pd.DataFrame(full_rows).to_csv(os.path.join(ROOT, 'registry', 'indicators_w2v1_full.csv'), index=False)
pd.DataFrame(report).to_csv(os.path.join(ROOT, 'registry', 'build_report.csv'), index=False)
print('indicators', len(index), 'values checked', checked, 'failures', check_failures, 'countries', len(country_latest))
sys.exit(1 if check_failures else 0)
