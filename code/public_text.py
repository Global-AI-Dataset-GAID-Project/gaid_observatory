"""Plain wording for visitors (D75).

The GAID dataset keeps each unit, menu entry and remark as the source or the dataset writes it. A visitor of the
GAID Observatory cannot read much of that wording, so this file holds the wording shown on the site. The values,
years and codes in the data never change here.

Used by code/build_data.py and code/build_site.py.
"""
import re

LISTED = 'Listed or not listed'
VOTE = 'Vote (yes, no, abstention or non-voting)'
INDEX01 = 'Index (0 to 1)'

# (indicator, unit in the GAID dataset) or (None, unit) -> unit shown on the site
UNITS = {
    ('W2-010', 'Endorsement (1 = listed)'): LISTED, ('W2-011', 'Endorsement (1 = listed)'): LISTED,
    ('W2-066', 'Endorsement (1 = listed)'): LISTED, (None, 'Membership (1 = listed)'): LISTED,
    (None, 'Roster (1 = listed)'): LISTED, (None, 'Binary (1 = listed)'): LISTED,
    (None, 'Indicator (1 = marked)'): LISTED, (None, 'Adequacy decision (1 = in force)'): LISTED,
    (None, 'Ratification (1 = ratified or acceded)'): LISTED, (None, 'Signature (1 = signed)'): LISTED,
    (None, 'Vote code (1 yes, 2 no, 3 abstention, 4 non-voting)'): VOTE,
    (None, '2 = Legislation, 1 = Draft Legislation, 0 = No Legislation'): 'Status (legislation, draft legislation or no legislation)',
    (None, 'Category (1 supports, 0 has not yet declared support, -1 does not support)'):
        'Position (supports, has not yet declared support or does not support)',
    (None, 'Code as given in the data file (0, 50 or 100)'): 'Status code (0, 50 or 100)',
    (None, 'Score (Y = 1, P = 0.5, N = 0)'): 'Score (1 = yes, 0.5 = partly, 0 = no)',
    (None, 'Score (as published)'): 'Score', (None, 'Score (as in the data file)'): 'Score',
    (None, 'Index (as in the data file)'): 'Index', (None, 'Unitless share-like score'): 'Score (0 to 1)',
    ('W2-035', 'Index'): INDEX01, ('W2-083', 'Index'): INDEX01,
    (None, 'Index (1 = usage share equal to working-age population share)'):
        'Index (1 = share of Claude.ai usage equals share of working-age population)',
    (None, 'Per cent'): 'Percent',
    ('W2-069', '%'): 'Percentage of tertiary graduates',
    (None, '% of service exports, BoP'): 'Percentage of total service exports',
    (None, 'BoP, current US$'): 'Current US dollars',
    (None, '% of total goods exports'): 'Percentage of total goods exports',
    (None, 'USD'): 'US dollars',
    ('W2-018', 'Count (cumulative 2016-25)'): 'Number of bills passed into law, 2016 to 2025',
    (None, 'Count of policy initiatives'): 'Number of policy initiatives',
    ('W2-027', 'Count'): 'Number of AI firms', ('W2-029', 'Count'): 'Number of AI start-ups',
    ('W2-030', 'Count'): 'Number of cloud availability zones', ('W2-032', 'Count'): 'Number of data centres',
    ('W2-036', 'Count'): 'Number of AI use cases', ('W2-041', 'Count'): 'Number of internet exchange points',
    ('W2-076', 'Count'): 'Number of patent families', ('W2-080', 'Count'): 'Number of incidents',
    ('W2-077', 'Count of patents'): 'Number of patents granted', ('W2-075', 'Patents'): 'Number of patent applications',
    ('W2-088', 'Count of citations'): 'Number of citations', ('W2-089', 'Number of works'): 'Number of research works',
    ('W2-086', 'Developers'): 'Number of developers', ('W2-087', 'Developers'): 'Number of developers',
    ('W2-087', 'Pushes'): 'Number of code uploads', ('W2-087', 'Organisations'): 'Number of organisations',
    ('W2-087', 'Repositories'): 'Number of code repositories',
    ('W2-070', 'Thousands'): 'Thousands of people', (None, 'Thousand persons'): 'Thousands of people',
    (None, 'Number of clusters'): 'Number of computer clusters', (None, 'Number of systems'): 'Number of supercomputers',
    (None, 'GW'): 'Gigawatts', (None, 'MW'): 'Megawatts', (None, 'TWh'): 'Terawatt-hours (billions of kilowatt-hours)',
    (None, 'gCO2e/kWh'): 'Grams of carbon dioxide equivalent per kilowatt-hour',
    (None, 'FLOP'): 'Floating-point operations (FLOP)',
    (None, 'TFlop/s'): 'TFlop/s (trillions of calculations per second)',
    (None, 'Mbit/s'): 'Megabits per second', (None, 'ms'): 'Milliseconds',
    (None, 'per 100 people'): 'Subscriptions per 100 people',
    (None, 'Per 10,000 LinkedIn members'): 'People per 10,000 LinkedIn members',
    (None, 'Ratio'): 'Ratio (1 = women and men are equal)',
}


def unit(iid, u):
    return UNITS.get((iid, u), UNITS.get((None, u), u))


def codes(u):
    """The meaning of each code of a categorical unit, read from the unit text of the GAID dataset."""
    m = re.search(r'\(([^)]*)\)', u or '')
    out = []
    for p in (m.group(1) if m else u or '').split(','):
        r = re.match(r'^\s*(-?\d+(?:\.\d+)?)\s*=?\s*(.*)$', p)
        if r and re.search('[a-z]', r.group(2), re.I) and not re.match(r'(or|and)\s', r.group(2).strip(), re.I):
            lab = r.group(2).strip()
            lab = {'Draft Legislation': 'Draft legislation', 'No Legislation': 'No legislation'}.get(lab, lab)
            out.append([float(r.group(1)), lab[0].upper() + lab[1:]])
    return out


# ── menu entries ───────────────────────────────────────────────────
Q14 = {
    'Q1': 'Question 1: the country has endorsed the OECD/G20 AI Principles',
    'Q2': 'Question 2: the country is implementing the OECD AI Principles',
    'Q3': 'Question 3: the country has endorsed the Universal Declaration of Human Rights',
    'Q4': 'Question 4: the country is implementing the Universal Declaration of Human Rights, judged by its Freedom House status',
    'Q5': 'Question 5: the public can take a meaningful part in making national AI policy',
    'Q6': 'Question 6: materials on AI policies and practices are readily available to the public',
    'Q7': 'Question 7: an independent agency or mechanism oversees AI',
    'Q8': 'Question 8: national AI policy includes fairness, accountability, transparency, the rule of law and fundamental rights',
    'Q9': 'Question 9: the law establishes a right to algorithmic transparency',
    'Q10': 'Question 10: the country has endorsed the Council of Europe AI Convention',
    'Q11': 'Question 11: the country is implementing the UNESCO Recommendation on the Ethics of AI',
    'Q12': 'Question 12: the data protection agency has sponsored the AI resolutions of the Global Privacy Assembly',
}
MENU = {
    'W2-002': {'Q2 2026': 'April to June 2026', 'Q1 2026': 'January to March 2026', 'H2 2025': 'July to December 2025', 'H1 2025': 'January to June 2025'},
    'W2-005': {'In the last 3 months': 'Any purpose, in the last 3 months', 'Manual': 'Manual workers',
               'Non-manual including the armed forces': 'Non-manual workers, including the armed forces',
               'Non ICT professionals': 'People who are not ICT professionals',
               'Nationals of another EU-Member State': 'Nationals of another EU member state',
               'Employees, self-employed, family workers': 'Employees, self-employed people and family workers'},
    'W2-006': {'Total - all activities': 'All activities', '10 or more': '10 or more employees', '250 or more': '250 or more employees',
               'From 10 to 49': '10 to 49 employees', 'From 50 to 249': '50 to 249 employees'},
    'W2-017': {'Implementation index (mean of regulation status, policy lever and enforcement level)': 'Overall score (average of the three scores below)',
               'Enforcement level (implementation)': 'Enforcement level', 'Policy lever (implementation)': 'Policy lever', 'Regulation status (implementation)': 'Regulation status'},
    'W2-019': {"Policy initiatives tagged 'artificial intelligence'": 'Policy initiatives on artificial intelligence',
               'All policy initiatives reported in the survey round': 'All policy initiatives reported in the survey'},
    'W2-022': {"Regulation of AI is needed (% agreeing: 'somewhat agree', 'agree' or 'strongly agree')": 'Regulation of AI is needed: somewhat agree, agree or strongly agree',
               'Current regulation and laws are adequate to make AI use safe, four items combined (% agreeing)': 'Current laws are adequate to make AI use safe: agree (average of four survey questions)',
               'Current regulation and laws are adequate to make AI use safe, four items combined (% disagreeing)': 'Current laws are adequate to make AI use safe: disagree (average of four survey questions)',
               'Current regulation and laws are adequate to make AI use safe, four items combined (% neutral)': 'Current laws are adequate to make AI use safe: neutral (average of four survey questions)'},
    'W2-024': {"No opinion, neither, don't know or refused": 'Neither, no opinion, don’t know or refused to answer'},
    'W2-026': {'NLP': 'Natural language processing', 'Mobile, platforms & Internet services': 'Mobile, platforms and internet services'},
    'W2-029': {'Companies listed': 'All companies in the dataset', 'Companies listed as Active': 'Companies marked as active'},
    'W2-030': {'Nine hyperscale cloud providers': 'All nine cloud providers'},
    'W2-031': {'Compute capacity (H100e)': 'Computing capacity (H100-equivalents)', 'Chip power (GW)': 'Electrical power of the chips (gigawatts)',
               'Number of units': 'Number of chips', 'Trade value (USD)': 'Trade value (US dollars)',
               'Cumulative since 2022 Q1': 'Total since January 2022', 'Annual total': 'Yearly total'},
    'W2-033': {'Operational at year end': 'In operation at the end of the year', 'First operational in the year': 'Started operating during the year',
               'H100-equivalents': 'Computing capacity (H100-equivalents)', 'Number': 'Number of computer clusters', 'Power capacity (MW)': 'Power capacity (megawatts)'},
    'W2-034': {"Share of the list's total Rmax": 'Share of the combined performance of all systems in the list',
               'Rmax of systems in the list, sum': 'Combined performance of the country’s systems in the list', 'Systems in the list (number)': 'Number of systems in the list'},
    'W2-035': {'OURdata: open, useful, reusable government data': 'OURdata Index, overall score', 'Data accessibility': 'OURdata Index: data accessibility',
               'Data availability': 'OURdata Index: data availability', 'Government support for data re-use': 'OURdata Index: government support for the reuse of data',
               'Digital government': 'Digital Government Index, overall score', 'Data-driven public sector': 'Digital Government Index: data-driven public sector',
               'Digital by design': 'Digital Government Index: digital by design', 'Government as a platform': 'Digital Government Index: government as a platform',
               'Open by default': 'Digital Government Index: open by default', 'Proactiveness': 'Digital Government Index: proactiveness', 'User-driven': 'Digital Government Index: user-driven'},
    'W2-036': {'All statuses': 'All use cases', 'Tagged generative AI': 'Use cases with generative AI'},
    'W2-039': {'Overall Maturity Index (GTMI)': 'GovTech Maturity Index, overall score', 'Core Government Systems Index (CGSI)': 'Core government systems',
               'Digital Citizen Engagement Index (DCEI)': 'Digital citizen engagement', 'Government Technology Enablers Index (GTEI)': 'Conditions that support government technology',
               'Public Service Delivery Index (PSDI)': 'Public service delivery'},
    'W2-041': {'Active Internet exchange points': 'Active internet exchange points', 'Planned Internet exchange points': 'Planned internet exchange points'},
    'W2-042': {'ICT Development Index (IDI), score': 'ICT Development Index, overall score', 'Meaningful Connectivity Pillar, score': 'Meaningful connectivity', 'Universal Connectivity Pillar, score': 'Universal connectivity'},
    'W2-043': {'Median minimum RTT': 'Median response time'},
    'W2-048': {'Digital infrastructure pillar': 'Digital infrastructure', 'Human capital and labour market policies pillar': 'Human capital and labour market policies',
               'Innovation and economic integration pillar': 'Innovation and economic integration', 'Regulation and ethics pillar': 'Regulation and ethics', 'Overall index': 'Overall score'},
    'W2-049': {'Global Innovation Index': 'Overall score'},
    'W2-050': {'Overall score (0 to 100)': 'Overall score'},
    'W2-051': {'ILIA total score (0 to 100)': 'Overall score', 'Dimension: enabling factors (Factores habilitantes) (0 to 100)': 'Enabling factors',
               'Dimension: governance (Gobernanza) (0 to 100)': 'Governance',
               'Dimension: research, development and adoption (Investigación, desarrollo y adopción) (0 to 100)': 'Research, development and adoption'},
    'W2-052': {'Demand': 'Electricity demand', 'Total generation, generation': 'Electricity generation'},
    'W2-055': {'Clean': 'All clean sources', 'Fossil': 'All fossil fuels', 'Renewables': 'All renewable sources'},
    'W2-057': {'AI models in the Epoch AI database': 'All AI models in the Epoch AI database'},
    'W2-061': {'Ai engineering skills': 'AI engineering skills', 'Ai literacy skills': 'AI literacy skills'},
    'W2-062': {'National generative AI exposure (employment-weighted Gmyrek et al. scores), all workers': 'All workers',
               'National generative AI exposure (employment-weighted Gmyrek et al. scores), men': 'Men',
               'National generative AI exposure (employment-weighted Gmyrek et al. scores), women': 'Women',
               'Mean exposure among blue-collar occupations': 'Blue-collar occupations', 'Mean exposure among white-collar occupations': 'White-collar occupations'},
    'W2-071': {'Thousand persons': 'Number of people employed'},
    'W2-076': {'All GenAI': 'All generative AI', 'GAN': 'Generative adversarial network (GAN)'},
    'W2-080': {'By year of occurrence': 'Incidents by the year in which they occurred', 'All incidents (in repository)': 'All incidents in the repository'},
    'W2-081': {'% of service exports, BoP': 'Percentage of total service exports', 'BoP, current US$': 'Value in US dollars'},
    'W2-083': {'Services trade restrictiveness index': 'Overall score'},
    'W2-084': {'Internet use in the past 12 months, female-to-male ratio': 'Internet use in the past 12 months, ratio of women to men'},
    'W2-085': {'Mobile phone ownership, female-to-male ratio': 'Mobile phone ownership, ratio of women to men'},
    'W2-086': {'Ai': 'AI', 'Agentic-ai': 'Agentic AI', 'Ai-agent': 'AI agent', 'Ai-agents': 'AI agents', 'Artificial-intelligence': 'Artificial intelligence', 'Chatgpt': 'ChatGPT',
               'Genai': 'GenAI', 'Generative-ai': 'Generative AI', 'Huggingface': 'Hugging Face', 'Langchain': 'LangChain', 'Llm': 'LLM', 'Llms': 'LLMs', 'Mcp': 'MCP',
               'Nlp': 'NLP', 'Openai': 'OpenAI', 'Opencv': 'OpenCV', 'Pytorch': 'PyTorch', 'Rag': 'RAG', 'Tensorflow': 'TensorFlow'},
    'W2-087': {'Developers who pushed code': 'Developers who uploaded code', 'Git pushes': 'Code uploads', 'Organisations with pushes': 'Organisations that uploaded code',
               'Repositories with pushes': 'Code repositories with uploads'},
    'W2-089': {'With primary topic in subfield 1702 Artificial Intelligence (full counting)': 'Research works on artificial intelligence',
               'With at least one author affiliated in the country (full counting), all fields': 'Research works in all fields'},
}
CHIPS = {'854231': 'Processors and controllers', '854232': 'Memory chips', '854233': 'Amplifiers', '854239': 'Other integrated circuits', '854290': 'Parts of integrated circuits'}


def menu(iid, t):
    """One menu entry as a visitor reads it."""
    if t in MENU.get(iid, {}):
        return MENU[iid][t]
    if iid == 'W2-003':
        r = re.match(r"Messages from users aged (\d+)-(\d+) ", t)
        if r: return 'Messages from users aged %s to %s (percent of messages from adults who gave an age)' % r.groups()
        if t.startswith('Messages from users aged 65+'): return 'Messages from users aged 65 or older (percent of messages from adults who gave an age)'
        r = re.match(r"Messages on topic '([^']+)'", t)
        if r: return 'Messages on the topic “%s” (percent of messages)' % {'Other/Unknown': 'Other or unknown'}.get(r.group(1), r.group(1))
        if t.startswith('Work-related messages'): return 'Messages related to work (percent of messages)'
        if t.startswith('Rank of messages per person'): return 'Rank by messages per person, last quarter of the year'
    if iid == 'W2-005':
        t = re.sub(r'^Females\b', 'Women', t); t = re.sub(r'^Males\b', 'Men', t); t = re.sub(r'^(All persons|Persons)\b', lambda m: 'All people' if m.group(1) == 'All persons' else 'People', t)
        t = re.sub(r'^(Women|Men|All people) (\d+)(?: to |-)(\d+)(?: years old)?', r'\1 aged \2 to \3', t)
        t = re.sub(r'aged (\d+)-(\d+)', r'aged \1 to \2', t)
        t = re.sub(r'(with (?:high|medium|low|no or low)) education', r'\1 formal education', t)
        return t.replace('years old or over', 'or older')
    if iid == 'W2-014':
        r = re.match(r'(Q\d+) ', t)
        return Q14[r.group(1)] if r else ('Total score' if t.startswith('Total') else t)
    if iid == 'W2-036':
        return re.sub(r'^Status: ', '', t)
    if iid == 'W2-049':
        return re.sub(r'^(IN|OUT)(\.\d)? ', '', t)
    if iid == 'W2-050':
        t = re.sub(r'^Digital sovereignty axis average: ', '', t); t = re.sub(r' \(0 to 100\)$', '', t)
        return t[0].upper() + t[1:]
    if iid in ('W2-072', 'W2-074'):
        return CHIPS[t[:6]]
    if iid == 'W2-076':
        return re.sub(r'^Mode: ', 'Type of data: ', t)
    if iid in ('W2-084', 'W2-085'):
        return t.replace('(%)', '(percent)')
    if iid == 'W2-086':
        return t.replace('-', ' ') if t != 'Scikit-learn' else 'scikit-learn'
    return t


# ── remarks shown when a visitor points at a value ─────────────────
MONTHS = 'January February March April May June July August September October November December'.split()


def day(iso):
    """2026-12-03, 2026-12 or 03/12/2026 as 3 December 2026 or December 2026."""
    if '/' in iso:
        d, m, y = iso.split('/')
    else:
        y, m, d = (iso.split('-') + [''])[:3]
    return ('%d ' % int(d) if d else '') + '%s %s' % (MONTHS[int(m) - 1], y)


def months(a, b):
    """2024-07 and 2024-12 as July to December 2024."""
    if a == b: return day(a)
    return ('%s to %s' % (MONTHS[int(a[5:7]) - 1], day(b))) if a[:4] == b[:4] else '%s to %s' % (day(a), day(b))


def num(n):
    return '{:,}'.format(int(str(n).replace(',', '')))


FLAG = {'b': '%s marks a break in the series, so the value is not fully comparable with earlier years.',
        'd': '%s notes that the definition differs from the definition used for other countries.',
        'e': '%s marks this value as an estimate.', 'u': '%s marks this value as having low reliability.'}
OECD_STATUS = {'Time series break': 'b', 'Definition differs': 'd', 'Low reliability': 'u'}
NO_DATE = 'The source gives no joining date, so the chart shows 2026, the year in which GAID recorded the list.'
QUARTER = {'1': 'first', '2': 'second', '3': 'third', '4': 'fourth'}
HALF = {'Q1': 'January to March', 'Q2': 'April to June', 'Q3': 'July to September', 'Q4': 'October to December',
        'H1': 'January to June', 'H2': 'July to December'}
QEND = {'1': 'March', '2': 'June', '3': 'September', '4': 'December'}


def _credit(t):
    r = re.search(r'credited by the chart: ([^,;]+), (\d{4})', t)
    out = 'The original data are from %s (%s).' % r.groups() if r else ''
    if 'asterisk' in t: out += ' The source marks this country with an asterisk and does not explain the asterisk.'
    return out


def _vote(t):
    r = re.search(r', (\d{4}-\d\d-\d\d); resolution totals: (\d+) yes, (\d+) no, (\d+) abstentions, (\d+) non-voting', t)
    return 'The vote took place on %s, with %s votes in favour, %s against and %s abstentions. %s countries did not vote.' % (
        (day(r.group(1)),) + r.groups()[1:])


def warning(iid, dims, s):
    """A warning under the chart about one doubtful value: (country, year, text under the chart, text at the value), or None."""
    if iid != 'W2-026': return None
    a = {int(y): v for y, v in s.get('SRB', [])}
    if a.get(2026, 0) < 55000: return None      # millions of US dollars
    field = (dims or {}).get('Field', 'All fields')
    what = 'of private investment in AI companies in Serbia for 2026' + ('' if field == 'All fields' else ' in the field “%s”' % field)
    before = ', compared with US$%d million for 2024' % round(a[2024]) if a.get(2024) else ''
    high = 'is unusually high and may be an error in the source.'
    return ('SRB', 2026, 'The source gives US$%d billion %s%s. The amount for 2026 %s' % (round(a[2026] / 1000), what, before, high), 'The amount %s' % high)


def note(iid, t):
    """A remark of the GAID dataset in plain words, or None if the remark only records files, tables or download dates."""
    if not isinstance(t, str) or not t.strip(): return None
    i = iid[3:]
    s = _note(i, t)
    return s.strip() if s else None


def _note(i, t):
    R = lambda p: re.search(p, t)
    if i == '001':
        return ('The respondents chose to take part in an online survey, so the respondents may not represent all software developers in the country. '
                'The chart shows a country only when at least 30 respondents answered.'
                + (' In 2025 the survey asked how often respondents used AI tools, and the percentage adds up everyone who used AI tools.' if 'summed' in t else ''))
    if i == '002':
        p, y = R(r'estimate for (\w\d) (\d{4})').groups()
        return ('Microsoft’s estimate for %s %s, based on data that Microsoft products send about their use. Microsoft adjusted the data for '
                'device market share, internet access and population.' % (HALF[p], y))
    if i == '003':
        end = ('OpenAI used a monthly sample of 1,000,000 messages sent from the personal ChatGPT accounts of adults and slightly changed the numbers at random '
               'to protect privacy. Business accounts are not included.')
        r = R(r'Mean of (\d+) monthly value\(s\), (\d{4}-\d\d) to (\d{4}-\d\d)')
        if r: return ('Average of the monthly values for %s. ' % months(r.group(2), r.group(3)) if r.group(1) != '1' else 'Value for %s. ' % day(r.group(2))) + end
        r = R(r'Quarter starting (\d{4})-(\d\d)-01; (\d+) countries')
        q = {'01': 'Q1', '04': 'Q2', '07': 'Q3', '10': 'Q4'}[r.group(2)]
        return 'Rank among %s countries for %s %s. ' % (r.group(3), HALF[q], r.group(1)) + end
    if i == '004':
        r = R(r'change from (\d{4}): ([+-])(\d+) percentage point'); a = ''
        if r: a = '%s percentage point%s %s than in %s. ' % (r.group(3), '' if r.group(3) == '1' else 's', 'higher' if r.group(2) == '+' else 'lower', r.group(1))
        elif R(r'no change from 2025'): a = 'The same percentage as in 2025. '
        return a + 'YouGov surveyed about 2,000 people online in January and February 2026. The respondents represent people who use the internet.'
    if i in ('005', '071'):
        r = R(r'flag (\w+)$')
        return ' '.join(FLAG[c] % 'Eurostat' for c in r.group(1)) if r else None
    if i == '006':
        r = R(r'observation status: (.*)$')
        return FLAG[OECD_STATUS[r.group(1)]] % 'The OECD' if r else None
    if i == '008':
        return ('The country is a member of the OECD.' if '(OECD member)' in t else 'The country is not a member of the OECD.') + ' The source does not say in which year the country adopted the principles.'
    if i in ('009', '065', '067'): return _vote(t)
    if i == '011':
        r = R(r'joined the commitment on (\d+ \w+ \d{4})')
        return 'The country joined on %s.' % r.group(1) if r else None
    if i in ('012', '013', '047', '073'): return NO_DATE
    if i == '014': return 'The score is based on developments up to early 2026.'
    if i == '015': return 'The original data are from Oxford Insights (2024) and the AI Index (2026). The source does not say which code means released, in development or no strategy.'
    if i == '016': return 'The rule took effect on 13 January 2025. The US government later withdrew the rule, and the Bureau of Industry and Security announced that the bureau would not enforce the rule.'
    if i == '017':
        d, c = R(r'last updated (\S+);.*confidence (\w+)').groups()
        return ('Last updated on %s. The source rates the confidence in this score as %s. According to the source, the AI model Claude estimated the score from public documents, '
                'and nobody has independently audited the scores.' % (day(d), c))
    if i == '018': return None
    if i == '019':
        r = R(r'; (\d+) initiative')
        return ('The source file does not show the topic of %s initiative%s correctly, so the number of initiatives on artificial intelligence may be too low.'
                % (r.group(1), '' if r.group(1) == '1' else 's')) if r else None
    if i in ('020', '023'):
        r = R(r'(\d{4}) edition figure as reprinted')
        if r: return 'The %s percentage is as printed in the 2026 edition of the Ipsos AI Monitor.' % r.group(1)
        return ('Ipsos surveyed 23,532 adults under the age of 75 online in 32 countries between 20 March and 3 April 2026, with about 500 or 1,000 adults per country. '
                'Ipsos weighted the answers to match the census profile of each country.')
    if i in ('021', '022'): return 'The online survey ran from November 2024 to January 2025, with about 1,000 respondents per country and quotas on age, gender and region.'
    if i == '024': return 'The interviews took place in %s. The percentage is of all respondents.' % R(r'fieldwork (\d{4})').group(1)
    if i in ('026', '077', '088'): return 'The source marks the number for this year as incomplete.' if 'incomplete' in t else None
    if i == '027': return 'The count includes firms in the PitchBook database that are valued at USD 500 million or more, in countries with a gross domestic product of at least USD 50 billion.'
    if i == '028': return 'The year is the year of the edition.' + (' The 2026 edition uses 2024 data, or 2023 data where 2024 values are missing.' if '2024 data' in t else '')
    if i == '029': return 'From the %s of the dataset.' % t.strip()
    if i == '030': return 'GAID added up the latest number of availability zones in every cloud region of the country. The count includes AWS Local Zones.'
    if i == '031':
        r = R(r'cumulative value at (\d{4}) Q(\d)')
        return ('Epoch AI’s estimate of the total from January 2022 to the end of %s %s.' % (QEND[r.group(2)], r.group(1))) if r else 'Epoch AI’s estimate for the four quarters of the year.'
    if i == '032' or i in ('061', '063', '070', '078', '079'): return _credit(t)
    if i == '033': return 'The number includes only the computer clusters known to Epoch AI.'
    if i == '034': return 'From the TOP500 list of %s. A supercomputer counts for the country where the supercomputer is installed.' % R(r'list of (\w+ \d{4})').group(1)
    if i == '036': return 'The number is a count of documented cases, not a national total. The source file is from September 2026.'
    if i == '037': return 'The United Nations places the country in the group “%s”.' % R(r'group: (.*)$').group(1)
    if i == '038': return 'The source was last updated in March 2022 and lists 97 of 179 countries.'
    if i == '039': return 'From the %s edition of the dataset.' % R(r'of the (\w+ \d{4}) file').group(1)
    if i in ('041', '089'): return 'The number is as of 3 December 2026.'
    if i == '043':
        r = R(r'over (\d+) months with at least 100 tests \((.*?)\); (\d+) tests')
        w = R(r'\(months 1-(\d+) of (\d{4})\)')
        n, k = int(r.group(1)), num(r.group(3))
        p = ' from January to %s %s' % (MONTHS[int(w.group(1)) - 1], w.group(2)) if w else ''
        return ('Median of %s monthly value%s%s, based on %s speed tests. A month counts only with at least 100 tests.' % (n if n > 9 else 'zero one two three four five six seven eight nine'.split()[n], '' if n == 1 else 's', p, k))
    if i == '044': return 'The Global Cyberlaw Tracker showed this status in December 2026. The data file of the tracker has no date.'
    if i == '045':
        a = 'The year is the year of the decision now in force.'
        r = R(r'partial decision: ([^;]*)')
        if r: a += ' The decision applies only to %s.' % r.group(1)
        if 'Law Enforcement' in t: a += ' The European Commission adopted decisions under the General Data Protection Regulation and the Law Enforcement Directive and renewed the decisions in December 2025.'
        r = R(r'decision of (\d+ \w+ \d{4})')
        if r: a += ' The European Commission adopted the decision on %s.' % r.group(1)
        return a
    if i == '046':
        r = R(r'^(signed|ratified or acceded) (\d\d/\d\d/\d{4}) \(status list of (.*?)\)')
        if not r: return None
        return '%s on %s, according to the African Union’s list of %s.' % ({'signed': 'Signed', 'ratified or acceded': 'Ratified or joined'}[r.group(1)], day(r.group(2)), r.group(3))
    if i == '049': return 'The World Intellectual Property Organization notes that data for this score are below the minimum that the organization requires.' if 'minimum' in t else None
    if i == '050':
        if 'fifth axis' in t: return 'The report gives the same average for “data economy and artificial intelligence”, because both averages use the same six indicators.'
        return 'The 2024 score is as printed in the 2026 report.' if '2024 edition' in t else None
    if i in ('052', '053', '055'): return 'Ember combined data from several sources.'
    if i == '056': return 'A model counts in the year in which the model was published.'
    if i in ('057', '058'): return 'A model counts in the year in which the model was published. A model developed in several countries counts in full for each country.'
    if i == '059': return 'The highest value among the models published in the year. Models with an unknown value are not included.'
    if i == '060':
        n, a, b = R(r'mean of (\d+) daily values, each a seven-day trailing average \((\S+) to (\S+)\)').groups()
        x = 'Average of %s daily values from %s to %s. Each daily value is itself an average of seven days. Indeed finds the job postings by AI keywords.' % (n, day(a), day(b))
        return x + (' Indeed deleted this series in August 2025, and the values are from the version of 7 July 2025.' if 'removed' in t else '')
    if i == '062':
        r = R(r'reliability (\w+);.*employment year (\d{4})')
        return 'The source rates the reliability of this score as %s. The score uses employment data for %s from the International Labour Organization.' % r.groups()
    if i == '064': return 'The position is as of August 2026, according to Automated Decision Research, the research arm of the Stop Killer Robots campaign.'
    if i == '066': return 'The list is as of 3 December 2026. More countries may still endorse the declaration.'
    if i == '068': return _coding(t)
    if i == '069':
        a = ['The value is zero or close to zero.'] if 'negligible' in t else []
        if 'NAT_EST' in t: a.append('The value is a national estimate.')
        if 'UIS_EST' in t: a.append('The value is an estimate by the UNESCO Institute for Statistics.')
        return ' '.join(a)
    if i in ('072', '074'):
        a = 'Exports to all countries added up.' if i == '072' else 'Imports from all countries added up.'
        return a + (' The trade database lists Taiwan as “Other Asia, not elsewhere specified”.' if '490' in t else '')
    if i == '076': return 'The number is the total for 2014 to 2023.' + (' The number includes patent families that name no specific type of AI model.' if 'no specific' in t else '')
    if i == '080': return 'The number includes incidents without a known single year of occurrence.' if 'without a single' in t else None
    if i in ('084', '085'):
        n, a, b = R(r'Mean of (\d+) monthly estimate\(s\), (\S+) to (\S+);').groups()
        return ('Average of the monthly estimates for %s.' % months(a, b) if n != '1' else 'Estimate for %s.' % day(a)) + ' A statistical model estimated the value from data on the audience of Facebook advertising and other data on the country.'
    if i in ('086', '087'):
        q = R(r'for quarters ([\d,]+)').group(1).split(',')
        w = [QUARTER[x] for x in q]
        a = 'Average of the four quarters of the year.' if len(q) == 4 else 'Value for the %s quarter of the year.' % w[0] if len(q) == 1 else 'Average of the %s quarters of the year.' % (', '.join(w[:-1]) + ' and ' + w[-1])
        return a + ' GitHub gives no value for a quarter with fewer than 100 active developers.'
    return None      # 007, 010, 035, 040, 042, 048, 051, 075, 081, 082, 083: tables, series codes and download dates only


OFFICE = {  # spelling faults in the source file
    'AGENCE NATIONALE DE REGLEMENTATION DES TELECOMMUJNICATIONS': 'Agence Nationale de Réglementation des Télécommunications',
    'Agency for statistics of Bosnia and Herzegovina': 'Agency for Statistics of Bosnia and Herzegovina',
    'Authority for Info-communciations Technology Industry of Brunei Darussalam': 'Authority for Info-communications Technology Industry of Brunei Darussalam',
    'Central Agency For Public Mobilization And Statistics (CAPMAS)': 'Central Agency for Public Mobilization and Statistics (CAPMAS)',
    'Central Organization for Statistics And Information Technology': 'Central Organization for Statistics and Information Technology',
    'Central Statistical Bureau of latvia': 'Central Statistical Bureau of Latvia',
    'Communications andI nformation Technology Commision': 'Communications and Information Technology Commission',
    'Federal Competitiveness and Statistics Authorithy': 'Federal Competitiveness and Statistics Authority',
    'InfoComm Development Authority of Singapore': 'Infocomm Development Authority of Singapore',
    'MINISTRY OF INFORMATION AND COMMUNICATIONS': 'Ministry of Information and Communications',
    'Ministriy of Sceience and ICT(MSIT)': 'Ministry of Science and ICT (MSIT)', 'Ministry of Science and ICT(MSIT)': 'Ministry of Science and ICT (MSIT)',
    'Ministry Of Transport and Communications': 'Ministry of Transport and Communications',
    'Ministry of Science, ICT & Future Planning(MSIP)': 'Ministry of Science, ICT and Future Planning (MSIP)',
    'National Institute of Statistics, Minsitry of Planning, Cambodia': 'National Institute of Statistics, Ministry of Planning, Cambodia',
    'PAKISTAN BUREAU OF STATISTICS': 'Pakistan Bureau of Statistics', 'STATISTICAL SERVICE OF CYPRUS': 'Statistical Service of Cyprus',
    'STATISTIK AUSTRIA': 'Statistik Austria', 'STATEC (Institut national de la statistique et des études économiques)': 'STATEC',
    'Servei d’studis - Ministeri de Finances': 'Servei d’Estudis, Ministeri de Finances',
    'Statistical Office Of the Slovak Republic': 'Statistical Office of the Slovak Republic',
    'Statistical office of the Republic of Serbia': 'Statistical Office of the Republic of Serbia',
    'Statistics Sweden (Statistiska centralbyrån )': 'Statistics Sweden (Statistiska centralbyrån)',
    'Telecommunications & Digital Gevernment Regulatory Authority': 'Telecommunications and Digital Government Regulatory Authority',
    'comminucations and information technology regulatory authority': 'Communications and Information Technology Regulatory Authority',
    'the Statistical Office in Szczecin': 'Statistical Office in Szczecin', 'ARTCI': 'Autorité de Régulation des Télécommunications/TIC de Côte d’Ivoire',
    'Национальный статистический комитет Республики Беларусь': 'National Statistical Committee of the Republic of Belarus'}
WORDNUM = {'three': '3', 'twelve': '12'}


def _coding(t):
    """Office and footnote of the ITU table on programming skills. The footnotes come in five languages; the facts that change the
    meaning of a value are repeated in plain English."""
    src, foot = re.match(r'source: (.*?)(?:; footnote: (.*))?$', t, re.S).groups()
    src = re.sub(r'\s+', ' ', src).strip()
    src = re.sub(r'(?<=\w) - (?=[A-Z])', ', ', OFFICE.get(src, src).split('; Statbel')[0])
    src = re.sub(r'^The (?=[A-Z])', 'the ', src).replace('Kazakhstan; Committee', 'Kazakhstan, Committee')
    out, f = ['Data from %s.' % src.rstrip('., ')], re.sub(r'\s+', ' ', foot or '')
    low = f.lower()
    r = (re.search(r'(?:aged?|ages|age group|between|from|возрасте|target population for survey .*? is|^) ?(\d\d?)\s*(?:-|–|to|amd|and)\s*(\d\d?)(?!\d)', low))
    o = re.search(r'(?:aged?|population aged|people|personas de|población de|más de|than|ages|asked only to individuals|^the|^) ?(\d\d?) ?(?:\+|years and (?:above|older)|years old and over|and (?:older|over|more)|years and older|years old|años y más|y más)', low)
    if r and int(r.group(1)) < int(r.group(2)): out.append('The value refers to people aged %s to %s.' % r.groups())
    elif o: out.append('The value refers to people aged %s and older.' % o.group(1))
    x = re.search(r'does not include (\d+) year old', low)
    if x: out.append('The value does not include people aged %s.' % x.group(1))
    m = re.search(r'(?:last|past)\s*(\d+|three|twelve) months', low)
    if re.search(r'\bever (?:performed|carried)|whenever in past|any occasion', low): out.append('The question asked whether people had ever written a computer program.')
    elif m: out.append('The question asked about the previous %s months.' % WORDNUM.get(m.group(1), m.group(1)))
    if re.search(r'computer users only|individuals having ever used a computer|who used computer|for those who use computer|usar computador|have used computer', low):
        out.append('The survey put the question only to people who use a computer.')
    elif re.search(r'forwarded to individuals having accessed the internet|covered only for persons who used internet|only includes persons who used internet', low):
        out.append('The survey put the question only to people who use the internet.')
    elif re.search(r'among (?:individuals using the )?internet|internet users|using the internet|used (?:the )?internet|scope: individuals', low):
        out.append('The value refers to people who use the internet.')
    if 'database' in low: out.append('The survey asked about programming and databases in one question.')
    if 'rendering software' in low: out.append('The survey asked about modelling, simulation and rendering software.')
    if re.search(r'estimated|approached by', low): out.append('The value is an estimate.')
    if 'preliminar' in low: out.append('The value is preliminary.')
    if 'wording of the question was changed' in low or 'change in reference period' in low:
        out.append('The survey question changed, so the value is not fully comparable with other years.')
    if 'unweighted' in low: out.append('The survey answers are not weighted.')
    if 'non-probabilistic' in low: out.append('The survey did not choose the respondents at random.')
    if re.search(r'not statistically reliable|unreliable|insufficient number|without precision|not representative|coeficiente de variación|coefficient of variation', low):
        out.append('The statistical office marks the value as unreliable.')
    return ' '.join(out)


# ── source, licence and coverage texts ─────────────────────────────
KIND = {   # source_kind in the registry -> (one source, several sources)
    'Signatory, membership, vote or legal status list': ('A list of countries that signed, joined, voted on or adopted an agreement or a law', 'Lists of countries that signed, joined, voted on or adopted an agreement or a law'),
    'Expert-coded or curated dataset': ('A dataset that experts built from documents and other records', 'Datasets that experts built from documents and other records'),
    'Compilation of other sources': ('A collection of data from other sources', 'Collections of data from other sources'),
    'Composite index': ('An index that combines several measures into one score', 'Indices that combine several measures into one score'),
    'Official statistics': ('Official statistics', 'Official statistics'),
    'Platform, administrative or measurement data': ('Records of an online platform, a public authority or a measuring instrument', 'Records of online platforms, public authorities and measuring instruments'),
    'Survey, opt-in or panel sample': ('A survey of volunteers or of members of a survey panel', 'Surveys of volunteers or of members of a survey panel'),
    'Patent and publication data': ('Records of patents or research publications', 'Records of patents and research publications'),
    'Research estimates': ('Estimates by researchers', 'Estimates by researchers'),
    'Survey, probability sample': ('A survey of a random sample of the population', 'Surveys of a random sample of the population'),
}


OWN_KIND = {   # chart or source -> its own words, where the words of KIND do not fit
    'W2-026': 'Records of investment in companies',
    'cset_eto_cat': 'Records of patents, research publications and investment in companies',
}


def kind(k, which=None):
    """The kind of source in plain words. `which` is the number of the chart or the id of the source."""
    return OWN_KIND.get(which, KIND[k][0])


def licence_line(group, short, source_name):
    """The licence line under a chart and in the downloaded files."""
    if group <= 3:
        return 'Chart: GAID Observatory, CC BY-NC 4.0. Data: %s.' % short
    if group == 4:
        return 'Chart and data: %s, the licence of the source.' % short
    return 'Data © %s. The GAID Observatory credits the source and cannot give permission to reuse the data.' % source_name


def coverage(n, share, missing_income, is_list, volunteers, last_year):
    """Which countries have data. The text ends without a full stop, because every page adds one."""
    if is_list:
        t = '%d countries and territories are on the list and account for %d percent of global AI activity' % (n, share)
    else:
        t = '%d countries and territories have data and account for %d percent of global AI activity' % (n, share)
    if missing_income:
        inc = [x.lower().replace(' income', '-income').replace('lower middle', 'lower-middle').replace('upper middle', 'upper-middle') for x in missing_income]
        t += '. No %s country %s' % (' or '.join(inc), 'is on the list' if is_list else 'has data')
    if volunteers:
        t += '. The people who answered the survey may not represent the whole population of a country'
    if last_year is not None and last_year < 2021:
        t += '. The latest data are from %d' % last_year
    return t


TERMS = [   # full term, abbreviation, whether "the" stands before the abbreviation
    ('Organisation for Economic Co-operation and Development', 'OECD', True),
    ('International Telecommunication Union', 'ITU', True),
    ('International Monetary Fund', 'IMF', True),
    ('Bank for International Settlements', 'BIS', True),
    ('Economic Commission for Latin America and the Caribbean', 'ECLAC', False),
    ('United Nations', 'UN', True),
    ('World Intellectual Property Organization', 'WIPO', False),
    ('UN Trade and Development', 'UNCTAD', False),
    ('information and communication technology', 'ICT', False),
    ('Responsible AI in the Military Domain', 'REAIM', False),
    ('Cross-Border Privacy Rules', 'CBPR', False),
    ('Center for AI and Digital Policy', 'CAIDP', True),
    ('AI, algorithmic and automation incidents and controversies', 'AIAAIC', False),
    ('graphics processing units', 'GPUs', False),
]


# abbreviations that some sources add to their own names; a page adds the abbreviation itself where the text needs it
_OWN = re.compile(r' \((?:UNCTAD|CAIDP|ITU|PCH|AFD|OECD|BIS|WIPO|UN DESA|IMF|JRC|DIESL|M-Lab|CBPR|GOV\.UK|CSET(?=, )|AIAAIC)\)')


def source_name(n):
    """The name of a source without its own abbreviation in brackets."""
    if n.startswith('AIAAIC ('):
        return n[len('AIAAIC ('):-1]
    return _OWN.sub('', n)


# parts of a page that keep their wording: headings, approved chart titles and questions, citations and references
_FIXED = re.compile(r'<h1.*?</h1>|<p class="question">.*?</p>|<p class="cq">.*?</p>|<p class="cmeta">.*?<br>|<span class="ph-label">.*?</span>'
                    r'|<a href="/grapher/.*?</a>|<div class="cite-box".*?</div>|<section class="refs">.*?</section>|<div class="refs">.*?</div>'
                    r'|<dt>Dataset</dt><dd>.*?</dd>|<p class="lede">.*?</p>|<noscript>.*?</noscript>|<[^>]*>', re.S)


def one_introduction(html):
    """Writes each term of TERMS in full with its abbreviation in brackets at the first mention on the page, and writes
    only the abbreviation after that. A term with a single mention is written in full, without the abbreviation."""
    fixed = []

    def keep(m):
        fixed.append(m.group(0))
        return '\x00%d\x01' % (len(fixed) - 1)
    html = _FIXED.sub(keep, html)
    for full, ab, the in TERMS:
        both = re.compile(r'(?P<the>\b[Tt]he )?(?P<full>\b' + re.escape(full) + r'\b)(?: \(' + ab + r'\))?|(?<![\w-])' + ab + r'(?![\w-])', re.I if len(full.split()) > 1 and ab in ('ICT', 'CBPR', 'GPUs') else 0)
        found = [m for m in both.finditer(html) if (m.group(0).endswith(')') or not re.match(r' Department|, Dag', html[m.end():m.end() + 12])) and (m.group('full') or not re.match(r' [A-Z]', html[m.end():m.end() + 2]))]
        if not any(m.group('full') for m in found):
            continue
        out, end = [], 0
        for n, m in enumerate(found):
            out.append(html[end:m.start()])
            end = m.end()
            if not m.group('full'):
                out.append(m.group(0) if n else full + ' (%s)' % ab if len(found) > 1 else full)
            elif n:
                out.append((m.group('the') or '' if the else '') + ab)
            else:
                out.append((m.group('the') or '') + m.group('full') + (' (%s)' % ab if len(found) > 1 else ''))
        html = ''.join(out) + html[end:]
    while '\x00' in html:
        html = re.sub('\x00(\\d+)\x01', lambda m: fixed[int(m.group(1))], html)
    return html


def shown_unit(u):
    """The unit beside a value on a page. A value is written in full there, as in US$12.3 billion, so the unit
    does not repeat "Millions of" or "Thousands of". The files for download keep the full unit."""
    s = re.sub(r'^(Millions|Thousands) of ', '', u)
    return s[0].upper() + s[1:]
