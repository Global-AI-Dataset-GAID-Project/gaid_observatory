"""Make a PDF of the methodology.

    python3 code/build_methodology_pdf.py

Reads the text from methodology/METHODOLOGY_indicator_selection.md, and the title, version, date and DOI from
METHODOLOGY in code/build_site.py. Writes zenodo/pdf/methodology.pdf. The PDFs of the topic articles stay as they are.
"""
import ast
import datetime
import html
import os
import re

import markdown

import build_article_pdfs as b

b.CSS += """
.t { font-size: 10pt; font-weight: 700; text-align: left; margin: 1.25em 0 .4em; break-after: avoid; }
table { width: 100%; border-collapse: collapse; margin: .4em 0 1.25em; font-size: 9pt; line-height: 1.2; }
table.wide { font-size: 8pt; }
th, td { text-align: justify; vertical-align: top; padding: 1.5pt 4pt; font-weight: 400; }
th { font-weight: 700; border-top: .75pt solid #000; border-bottom: .75pt solid #000; }
tbody tr:last-child td { border-bottom: .75pt solid #000; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
ul, ol { padding-left: 54pt; }
li { orphans: 2; widows: 2; }
"""
WIDTHS = {2: (75, 25), 3: (18, 41, 41), 5: (21, 36, 25, 8, 10)}


def settings():
    """METHODOLOGY as typed in code/build_site.py."""
    for node in ast.parse(open(os.path.join(b.ROOT, 'code', 'build_site.py'), encoding='utf-8').read()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'METHODOLOGY':
            return ast.literal_eval(node.value)


def table(m):
    cols = m.group(0).split('</thead>')[0].count('<th>') + m.group(0).split('</thead>')[0].count('<th ')
    wide = ' class="wide"' if cols == 5 else ''
    return '<table%s><colgroup>%s</colgroup>%s' % (
        wide, ''.join('<col style="width:%d%%">' % w for w in WIDTHS[cols]), re.sub(r' style="[^"]*"', '', m.group(0))[7:])


def body(text):
    out = markdown.markdown(text.split('\n', 1)[1], extensions=['tables'])
    out, refs = out.split('<h2>References</h2>')
    out = re.sub(r'<table>.*?</table>', table, out, flags=re.S)
    out = re.sub(r'<p><strong>([^<]*[^.<])</strong></p>', r'<p class="t">\1</p>', out)
    out, refs = out.replace('<p>', '<p class="b">'), refs.replace('<p>', '<p class="r">')
    out = re.sub(r'(<li>\s*)<p class="b">', r'\1<p>', out)
    refs = re.sub(r'(<a [^>]*>)([^<]+)</a>', lambda m: m.group(1) + re.sub(r'(?<=[/._=?&-])(?=[^/])', '<wbr>', m.group(2)) + '</a>', refs)
    return (out + '<h2>References</h2>' + refs).replace('href="/', 'href="%s/' % b.SITE)


if __name__ == '__main__':
    m = settings()
    d = datetime.date.fromisoformat(m['date'])
    front = ['Jason Hung', b.PUBLISHER, 'Version %s, %d %s' % (m['version'], d.day, d.strftime('%B %Y')),
             b.inline('https://doi.org/' + m['doi'] if m['doi'] else b.SITE + '/methodology/')]
    text = open(os.path.join(b.ROOT, 'methodology', 'METHODOLOGY_indicator_selection.md'), encoding='utf-8').read()
    page = '<h1>%s</h1>%s%s' % (html.escape(m['title']), ''.join('<p class="c">%s</p>' % x for x in front), body(text))
    page = page.replace('</p><p class="b">', '</p><p class="c">&nbsp;</p><p class="b">', 1)
    path = os.path.join(b.OUT, 'pdf', 'methodology.pdf')
    chrome = b.Chrome()
    try:
        chrome.pdf(m['title'], page, path)
    finally:
        chrome.close()
    print(path)
