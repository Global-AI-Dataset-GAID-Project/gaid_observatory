"""Make a PDF and a Zenodo description of each topic article.

    python3 code/build_article_pdfs.py

Reads the article texts from registry/topic_articles and the title, date and DOI of each article from ARTICLES in
code/build_site.py. Writes one PDF per article to zenodo/pdf, and zenodo/records.json with the fields that a Zenodo
record needs. Google Chrome makes the PDFs. Run the script again after a text, a title, a date or a DOI has changed.
"""
import ast
import base64
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import websocket  # websocket-client, installed with Anaconda

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'zenodo')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SITE = 'https://observatory.aiinsocietyhub.com'
ORCID = '0000-0002-0267-3925'
DATASET_DOI = '10.7910/DVN/CO99MB'
PUBLISHER = 'GAID Observatory, AI in Society'

FONT = 'https://fonts.googleapis.com/css2?family=Old+Standard+TT:ital,wght@0,400;0,700;1,400&display=block'
CSS = """
@page { size: A4; margin: 2.2cm 2cm; }
* { margin: 0; padding: 0; }
body { font: 11pt/1.25 'Old Standard TT', 'Times New Roman', serif; color: #000; text-align: justify; }
a { color: inherit; text-decoration: none; }
.c { text-align: center; }
h1, h2, h3 { font-size: 11pt; line-height: 1.25; break-after: avoid; }
h1 { text-align: center; font-weight: 700; }
h2 { font-weight: 700; margin: 1.25em 0; text-align: left; }
h3 { font-weight: 400; font-style: italic; margin: 1.25em 0; text-indent: 36pt; text-align: left; }
.b { text-indent: 36pt; orphans: 2; widows: 2; }
.r { padding-left: 1cm; text-indent: -1cm; break-inside: avoid; }
"""


def articles():
    """ARTICLES as typed in code/build_site.py."""
    source = open(os.path.join(ROOT, 'code', 'build_site.py'), encoding='utf-8').read()
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'ARTICLES':
            return ast.literal_eval(node.value)
    sys.exit('ARTICLES is not in code/build_site.py')


def inline(text):
    """One line of an article as HTML, with italics, links and places where a long address may break."""
    def link(m):
        url = m.group(0)
        return '<a href="%s">%s</a>' % (url, re.sub(r'(?<=[/._=?&-])(?=[^/])', '<wbr>', url))
    text = html.escape(text, quote=False)
    text = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', text)
    return re.sub(r'https?://[^\s<]+[^\s<.,)]', link, text)


def read_article(dom):
    """The name of the domain, the plain text of the first part, and the whole text as HTML."""
    name, first, body, part = '', [], [], 0
    for line in open(os.path.join(ROOT, 'registry', 'topic_articles', dom + '.md'), encoding='utf-8').read().split('\n'):
        if line.startswith('### '):
            body.append('<h3>%s</h3>' % inline(line[4:]))
        elif line.startswith('## '):
            part += 1
            body.append('<h2>%s</h2>' % inline(line[3:]))
        elif line.startswith('# '):
            name = line[2:]
        elif line:
            if part == 1:
                first.append(line.replace('*', ''))
            body.append('<p class="%s">%s</p>' % ('r' if part == 4 else 'b', inline(line)))
    return name, first, '\n'.join(body)


class Chrome:
    """One hidden Chrome window that prints pages to PDF."""
    def __init__(self):
        self.dir, self.n = tempfile.mkdtemp(prefix='gaid-pdf-'), 0
        self.process = subprocess.Popen(
            [CHROME, '--headless=new', '--remote-debugging-port=0', '--remote-allow-origins=*', '--user-data-dir=' + self.dir,
             '--no-first-run', '--no-default-browser-check', '--disable-quic', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        address = next(m.group(0) for m in (re.search(r'ws://\S+', line) for line in self.process.stderr) if m)
        self.ws, self.session = websocket.create_connection(address, timeout=30), None
        target = self.call('Target.createTarget', url='about:blank')['targetId']
        self.session = self.call('Target.attachToTarget', targetId=target, flatten=True)['sessionId']
        self.call('Page.enable')
        self.load_font()

    def call(self, method, **params):
        self.n += 1
        self.ws.send(json.dumps(dict(id=self.n, method=method, params=params, **({'sessionId': self.session} if self.session else {}))))
        while True:
            answer = json.loads(self.ws.recv())
            if answer.get('id') == self.n:
                if 'error' in answer:
                    raise RuntimeError(answer['error']['message'])
                return answer['result']

    def script(self, code):
        result = self.call('Runtime.evaluate', expression=code, awaitPromise=True, returnByValue=True)
        if 'exceptionDetails' in result:
            raise RuntimeError(result['exceptionDetails']['text'])
        return result['result'].get('value')

    def load_font(self):
        """Open an empty page with the font. The page stays open, and every article is written into it."""
        frame = self.call('Page.getFrameTree')['frameTree']['frame']['id']
        self.call('Page.setDocumentContent', frameId=frame, html=(
            '<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title></title><style>%s</style></head><body></body></html>' % CSS))
        attempt = """new Promise(done => {
            document.querySelectorAll('link').forEach(l => l.remove());
            const l = document.createElement('link'), faces = ['400 11pt', '700 11pt', 'italic 400 11pt'];
            l.rel = 'stylesheet'; l.href = %s; l.onerror = () => done(false);
            l.onload = () => Promise.all(faces.map(f => document.fonts.load(f + ' "Old Standard TT"', 'Aa\u2019\u2013')))
                .then(r => done(r.every(x => x.length)), () => done(false));
            setTimeout(() => done(false), 8000);
            document.head.append(l);
        })""" % json.dumps(FONT)
        for _ in range(8):  # a request to Google Fonts can fail, so try again
            if self.script(attempt):
                return
        sys.exit('The font Old Standard TT did not load. Check the internet connection.')

    def pdf(self, title, body, path):
        ready = self.script('document.title = %s; document.body.innerHTML = %s; document.fonts.ready.then(() => document.fonts.status)' % (
            json.dumps(title), json.dumps(body)))
        assert ready == 'loaded', ready
        data = self.call('Page.printToPDF', preferCSSPageSize=True, printBackground=False)['data']
        open(path, 'wb').write(base64.b64decode(data))

    def close(self):
        self.session = None
        try:
            self.call('Browser.close')
        except Exception:
            pass
        try:
            self.process.wait(10)
        except subprocess.TimeoutExpired:
            self.process.kill()
        shutil.rmtree(self.dir, ignore_errors=True)


def make(chrome, dom, record):
    name, first, body = read_article(dom)
    title, date, doi = record.get('title') or name, record.get('date') or '', record.get('doi') or ''
    page = '%s/topics/%s/' % (SITE, dom)
    front = ['Jason Hung', PUBLISHER]
    if date:
        d = datetime.date.fromisoformat(date)
        front.append('%d %s' % (d.day, d.strftime('%B %Y')))
    front.append(inline('https://doi.org/' + doi if doi else page))
    top = '<h1>%s</h1>%s' % (html.escape(title), ''.join('<p class="c">%s</p>' % x for x in front))
    chrome.pdf(title, top + body, os.path.join(OUT, 'pdf', dom + '.pdf'))
    return dict(
        domain=dom, file='pdf/%s.pdf' % dom, title=title, resource_type='Report', publication_date=date, doi=doi,
        creator=dict(name='Hung, Jason', orcid=ORCID), publisher=PUBLISHER, language='eng', licence='cc-by-4.0',
        description=first + ['The article is also on the website of the GAID Observatory, with charts, at %s' % page],
        keywords=['artificial intelligence', name.lower().replace(' ai', ' AI'), 'cross-country data', 'Global AI Dataset (GAID)'],
        related=[dict(relation='is variant form of', identifier=page), dict(relation='references', identifier='https://doi.org/' + DATASET_DOI)])


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'pdf'), exist_ok=True)
    typed = articles()
    domains = sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, 'registry', 'topic_articles')) if f.endswith('.md'))
    chrome = Chrome()
    try:
        records = [make(chrome, dom, typed.get(dom, {})) for dom in domains]
    finally:
        chrome.close()
    with open(os.path.join(OUT, 'records.json'), 'w', encoding='utf-8') as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    print('%d PDFs and %d records in %s' % (len(records), len(records), OUT))
