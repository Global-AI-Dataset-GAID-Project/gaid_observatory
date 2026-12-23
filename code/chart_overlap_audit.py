"""Overlap audit of every chart (decision D34).

Opens every chart page on the local preview (port 8080) at 1,300 and 390 pixels (or the widths in AUDIT_WIDTHS, e.g. AUDIT_WIDTHS=820), in every view the
chart offers, and in every setting that changes the drawing (logarithmic axes, relative change,
all countries on the bar chart, logarithmic scatter axes). In each state it measures every visible
piece of text in the chart area (axis labels, country labels, legend, timeline, notes, footer) and
reports
  - text on dot / text on bar: a piece of text that covers a dot, a ring or a bar;
  - overlap: two pieces of text whose boxes intersect by more than 1.5 pixels both ways;
  - clipped: a piece of chart text that runs outside its chart drawing.
Run: python3 -P code/chart_overlap_audit.py [slug ...]     (needs playwright)
Writes /tmp/gaid_chart_audit.json and prints a summary.
"""
import asyncio, glob, json, os, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'http://localhost:8080'
QUERY = os.environ.get('AUDIT_QUERY', '')   # e.g. country=USA~CHN to test other selections
WIDTHS = [int(w) for w in os.environ.get('AUDIT_WIDTHS', '1300,390').split(',')]
COLLECT = r"""() => {
  const root = document.querySelector('#grapher .gr-main'); if (!root) return {items: [], err: 'no chart'};
  const vis = el => { for (let e = el; e && e !== root.parentElement; e = e.parentElement) { const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return false; } return true; };
  const items = [];
  root.querySelectorAll('svg text').forEach((t, k) => {
    if (!t.textContent.trim() || !vis(t)) return;
    const r = t.getBoundingClientRect(), s = t.ownerSVGElement.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return;
    items.push({id: 's' + k, svg: true, x: r.left, y: r.top, w: r.width, h: r.height, t: t.textContent.trim().slice(0, 40),
                box: [s.left, s.top, s.right, s.bottom]});
  });
  const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n, k = 0;
  while (n = walk.nextNode()) {
    const el = n.parentElement; if (!n.textContent.trim() || el.closest('svg') || !vis(el)) continue;
    const rg = document.createRange(); rg.selectNodeContents(n); let j = 0;
    for (const q of rg.getClientRects()) { if (q.width < 1 || q.height < 1) continue;
      items.push({id: 'h' + k + '.' + (j++), node: k, x: q.left, y: q.top, w: q.width, h: q.height, t: n.textContent.trim().slice(0, 40)}); }
    k++;
  }
  const marks = [];   // dots, rings and bars: text may not sit on any of them
  root.querySelectorAll('svg circle, svg rect.bar').forEach(m => {
    if (!vis(m)) return; const cs = getComputedStyle(m);
    const painted = (cs.fill !== 'none' && !/rgba\(0, 0, 0, 0\)|transparent/.test(cs.fill) && parseFloat(cs.fillOpacity) > 0.05) || (cs.stroke !== 'none' && parseFloat(cs.strokeWidth) > 0);
    if (!painted) return; const r = m.getBoundingClientRect(); if (r.width < 2) return;
    marks.push({circle: m.tagName === 'circle', x: r.left, y: r.top, w: r.width, h: r.height});
  });
  return {items, marks};
}"""


def problems(items, marks=()):
    out = []
    for A in items:
        if not A.get('svg'):
            continue
        for m in marks:
            if m['circle']:
                cx, cy, r = m['x'] + m['w'] / 2, m['y'] + m['h'] / 2, m['w'] / 2
                nx, ny = max(A['x'], min(cx, A['x'] + A['w'])), max(A['y'], min(cy, A['y'] + A['h']))
                if (nx - cx) ** 2 + (ny - cy) ** 2 < (r - 1) ** 2:
                    out.append(('text on dot', A['t']))
                    break
            else:
                ox = min(A['x'] + A['w'], m['x'] + m['w']) - max(A['x'], m['x'])
                oy = min(A['y'] + A['h'], m['y'] + m['h']) - max(A['y'], m['y'])
                if ox > 1.5 and oy > 1.5:
                    out.append(('text on bar', A['t']))
                    break
    for a in range(len(items)):
        A = items[a]
        if A.get('svg'):
            l, t, r, b = A['box']
            if A['x'] < l - 1 or A['x'] + A['w'] > r + 1 or A['y'] < t - 1 or A['y'] + A['h'] > b + 1:
                out.append(('clipped', A['t']))
        for c in range(a + 1, len(items)):
            B = items[c]
            if 'node' in A and A.get('node') == B.get('node'):
                continue
            ox = min(A['x'] + A['w'], B['x'] + B['w']) - max(A['x'], B['x'])
            oy = min(A['y'] + A['h'], B['y'] + B['h']) - max(A['y'], B['y'])
            if ox > 1.5 and oy > 1.5:
                out.append(('overlap', A['t'], B['t']))
    return out


async def tabs(pg):
    return await pg.evaluate("[...document.querySelectorAll('#grapher .tab[role=tab]')].map(t=>t.textContent)")


async def click_text(pg, sel, text):
    return await pg.evaluate("([s,t])=>{const b=[...document.querySelectorAll(s)].find(x=>x.textContent.trim().startsWith(t));if(b){b.click();return true}return false}", [sel, text])


async def audit_page(b, slug, width, res):
    pg = await b.new_page(viewport={'width': width, 'height': 1000})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    try:
        await pg.goto('%s/grapher/%s/%s' % (BASE, slug, ('?' + QUERY) if QUERY else '')); await pg.wait_for_timeout(600)
        for tab in await tabs(pg):
            if tab == 'Table':
                continue
            await click_text(pg, '#grapher .tab[role=tab]', tab); await pg.wait_for_timeout(350)
            states = [('base', [])]
            setting = await pg.evaluate("[...document.querySelectorAll('#grapher .gr-tabs .btn')].map(x=>x.textContent.trim())")
            for s in setting:
                if s.startswith('y: ') or s.startswith('x: ') or s.startswith('Display relative') or s.startswith('Showing'):
                    states.append((s, [s]))
            if tab == 'Scatter' and sum(s[:3] in ('x: ', 'y: ') for s in setting) == 2:
                states.append(('both logarithmic', [s for s in setting if s[:3] in ('x: ', 'y: ')]))
            for name, clicks in states:
                for c in clicks:
                    await click_text(pg, '#grapher .gr-tabs .btn', c); await pg.wait_for_timeout(300)
                got = await pg.evaluate(COLLECT)
                for p in problems(got['items'], got.get('marks', [])):
                    res.append(dict(slug=slug, width=width, view=tab, state=name, kind=p[0], text=list(p[1:])))
                for c in clicks:   # switch back so states do not stack
                    cur = await pg.evaluate("[...document.querySelectorAll('#grapher .gr-tabs .btn')].map(x=>x.textContent.trim())")
                    back = {'y: logarithmic': 'y: logarithmic', 'x: logarithmic': 'x: logarithmic'}
                    for t in cur:
                        if t in back or t == 'Showing all countries' or (t.startswith('Display relative') and await pg.evaluate("[...document.querySelectorAll('#grapher .gr-tabs .btn.on')].some(x=>x.textContent.startsWith('Display relative'))")):
                            await click_text(pg, '#grapher .gr-tabs .btn', t); await pg.wait_for_timeout(250)
                            break
        for e in errs:
            res.append(dict(slug=slug, width=width, view='-', state='-', kind='page error', text=[e[:120]]))
    finally:
        await pg.close()


async def main(slugs):
    res, n = [], 0
    async with async_playwright() as p:
        b = await p.chromium.launch()
        jobs = [(s, w) for s in slugs for w in WIDTHS]
        q = asyncio.Queue()
        for j in jobs:
            q.put_nowait(j)

        async def worker():
            nonlocal n
            while not q.empty():
                s, w = q.get_nowait()
                try:
                    await audit_page(b, s, w, res)
                except Exception as e:
                    res.append(dict(slug=s, width=w, view='-', state='-', kind='audit error', text=[str(e)[:120]]))
                n += 1
        await asyncio.gather(*[worker() for _ in range(5)])
        await b.close()
    json.dump(res, open('/tmp/gaid_chart_audit.json', 'w'), indent=0)
    from collections import Counter
    print('pages x widths audited:', n, '| problems:', len(res))
    print(Counter((r['kind'], r['view'], r['state'] if r['state'] in ('base',) else 'setting') for r in res).most_common(20))


if __name__ == '__main__':
    slugs = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(ROOT, 'site', 'grapher', '*', 'index.html')))
    asyncio.run(main(slugs))
