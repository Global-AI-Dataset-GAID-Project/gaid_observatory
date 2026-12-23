# GAID Observatory: data build, later waves and visitor counting

Status: approved by Jason Hung on 21 December 2026 (decisions.md, D12 and D13).

## 1. Data build

One Python script (build/build_data.py, to be written) reads the GAID master parquet file and the registry files, and writes:

- one JSON file per indicator (data/indicators/<slug>.json): values by country and year, every breakdown mapped under rule G2, the views allowed (design/CHART_SPECIFICATION.md, Section 1), title, subtitle, unit, footer text, licence, default countries and related charts;
- one CSV file per indicator whose licence group allows a download (D5);
- one JSON list of all indicators (data/index.json), read by the home, topic and search pages;
- one JSON file per country (data/countries/<ISO3>.json), read by the country page.

Rules:

- Chart URLs are /grapher/<slug>. The slug comes from the chart title, for example share-of-working-age-population-using-ai. A published slug never changes; a renamed chart keeps its old slug.
- Before writing, the build checks every value it writes against the master file and stops on any mismatch.
- The build writes a report listing each indicator, its views, its licence and the number of countries.
- Python only. No Streamlit.

## 2. Later GAID waves

- When a new wave is released, the selection rule (methodology/METHODOLOGY_indicator_selection.md) is run again on it.
- Each continuing indicator keeps its slug and its page. Every chart states the wave it draws on.
- The methodology page lists the indicators added and dropped.
- An indicator dropped in a later wave keeps its page, with the last wave’s data and a note saying so, so that links do not break.

## 3. Visitor counting and privacy

Cloudflare Web Analytics (D13): it sets no cookies, so no cookie banner is needed, it costs nothing, and the aiinsocietyhub.com domain already runs through Cloudflare. The existing gaid.aiinsocietyhub.com site uses Google Analytics (ID G-ZJ38JRD4BZ); the Observatory does not, unless Jason Hung later asks for its visits to be counted together with the other AI in Society sites, which would require a cookie banner.
