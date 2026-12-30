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

Google Analytics (D87, in place of the choice in D13). The Observatory has its own property in Google Analytics, with the measurement ID G-TY6V3BGZ8J. The script `site/assets/analytics.js` shows a small notice with the buttons “Allow” and “Decline”, and asks Google for nothing before a visitor presses “Allow”. “Decline” deletes the Google Analytics cookies of the Observatory. The “Cookies” button at the bottom of every page opens the notice again. The cookies belong to observatory.aiinsocietyhub.com only, and Google’s advertising features are off. Charts shown inside other websites have no notice and count no visits. The script counts visits only on the live address, so a local copy never adds visits.
