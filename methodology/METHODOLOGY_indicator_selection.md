# GAID Observatory: how indicators are selected

Version 1, drafted 21 December 2026, for the Global AI Dataset (GAID) dataset wave 2, version 1 (gaid_w2_v1, doi:10.7910/DVN/CO99MB).

Status: Rule G2 was approved by Jason Hung on 21 December 2026. On the same day he approved the list of questions in Section 5, after dropping two indicators with data for only two countries (W2-025 and W2-054), which leaves 87 indicators. He approved the whole two-stage method (gates G1 to G5 and the selection criteria of Section 4) the same day. This version is final for wave 2, version 1.

This document is written so that it can later become the Methodology page of the GAID Observatory (observatory.aiinsocietyhub.com) and the methodology file of the Observatory’s public GitHub repository.

## 1. Why the Observatory selects indicators

Wave 2, version 1 of the GAID dataset records 4,833,438 values for 24,622 metrics from 126 sources, covering 250 countries and territories from 1946 to 2026. The metric dictionary lists 24,648 source-metric pairs, because 26 metric names appear in more than one source. No reader can browse 24,648 charts. Our World in Data, OECD.AI and World Bank Open Data, each run by a large team, present a selected set of indicators and offer the full data for download. The GAID Observatory follows the same practice. Every metric remains in the GAID dataset on Harvard Dataverse, and the Observatory presents a selected set of indicators drawn from it.

Most GAID metrics are not separate measures. The 9,438 Eurostat enterprise AI metrics, for example, measure one thing, the share of enterprises using AI, published separately for each economic activity, enterprise size class, AI technology and base. The selection therefore works on measures and not on individual metrics.

A first version of this rule (21 December 2026) used coverage alone and admitted 99.1 percent of the metrics, because every breakdown of every template entered the site. Jason Hung rejected that version because it selected nothing. In the present rule, coverage decides only whether a measure is eligible. Importance decides which measures are presented.

## 2. Definitions

- **Metric**: one value of the Metric column of the GAID master file, as listed in the metric dictionary.
- **Measure**: one quantity, such as the share of enterprises using AI, which a source may publish as many metrics, one for each breakdown.
- **Breakdown**: a split of a measure by sex, age, education, location, enterprise size, economic activity, category of activity, index pillar, survey answer or unit.
- **Main value**: the value of a measure for the whole population, all enterprises or the overall index.
- **Indicator**: a selected measure, shown on the Observatory as one chart that opens on its main value and offers its breakdowns as options.
- **Domain**: the Domain column of the GAID master file (codebook, Section 3). Every indicator takes the domain that the codebook gives its metrics.

## 3. Stage 1: eligibility gates

A measure is eligible only if it passes all five gates.

**G1. Not an auxiliary series.** Sample sizes and weighted bases (n), counts of days with data, posterior percentiles, standard errors and high or low bounds are not measures. They are shown inside the chart of the measure they support: bounds as an uncertainty band, sample sizes in the tooltip and the table.

**G2. One measure, one indicator, with its breakdowns as options.** A measure published in several breakdowns (by sex, age, education, location, firm size, sector, category, index pillar, survey answer or unit) enters the selection once. Its chart opens on the main value for the whole population, all enterprises or the overall index, so that countries are compared on the same basis. Every breakdown that GAID records for that measure is attached to the indicator as a selectable option on the same chart, and is never presented as a separate indicator. A breakdown is selected as an indicator in its own right only when the question concerns the gap itself, as in the gender gap in internet use.

**G3. Coverage.** The measure passes at least one of five coverage routes.

| Route | Test | Purpose |
|---|---|---|
| A. Breadth | 50 or more countries, in at least 4 of the 7 World Bank regions | Global comparison |
| B. Weight | The countries covered account for at least as much AI activity as the two countries with the most AI activity combined (in wave 2, the United States and China, 29.98 percent), with at least 2 countries | Admits measures with few countries that include the main AI powers |
| C. Official panel | Official statistics, a probability-sample survey, or a composite index published by an intergovernmental body (OECD, UN, ITU, World Bank, IMF, WIPO, or ECLAC jointly with CENIA), covering 20 or more countries | Admits complete EU and OECD official panels |
| E. Status list | Signatory, membership, vote or legal status lists | A list records only the countries listed, so a country count cannot judge it. The chart shows listed countries and marks all others as not listed, never as zero. |
| F. Regional panel | 20 or more countries, at least half of them in one World Bank region | Admits regional panels from Africa, the Arab region and Latin America, whose countries account for little AI activity |

The AI activity weight uses wave 2 data only. For each country it is the mean of two shares: the country’s share of AI research works from 2021 to 2025 (OpenAlex, works with primary topic in subfield 1702 Artificial Intelligence, full counting, 208 countries) and its share of GitHub developers in 2025 (Developers who pushed code, quarterly average, 231 countries). Both shares use complete calendar years only. Epoch AI chip imports were tested as a third component and rejected, because Epoch AI reports EU imports as one aggregate, so Germany, France, Italy and the Netherlands record no value. In wave 2 the United States accounts for 16.1 percent of AI activity, China 13.9 percent, India 10.6 percent, the G7 32.0 percent, the OECD members 48.5 percent and the EU27 16.1 percent. World Bank regions come from the World Bank country API (api.worldbank.org/v2/country).

**G4. Recency.** The last year with data is no more than five years before the wave year (2021 or later for wave 2). An older series may be shown on its domain page as a historical series, but it cannot answer a question in Section 5.

**G5. One canonical variant.** Where a source publishes the same measure in several variants that are not breakdowns (national currency and US dollars, current and constant prices, patent office, application or priority date, applicant or inventor), one variant is chosen: US dollars, constant prices where published, the office with the widest country coverage, application date and applicant. Where a source publishes editions that it does not state to be comparable, the latest edition is used and earlier editions are shown as options on the same chart.

In wave 2 the gates reduce the 24,648 source-metric pairs to about 1,260 eligible measures, counted with an approximate name-matching filter for breakdowns.

## 4. Stage 2: selection by question

Each domain has a short list of questions that a researcher or policymaker would ask about AI in a country, at most six questions per domain. Each question is answered by one indicator. Where several eligible measures answer the same question, the following criteria are applied in order, and the first criterion that separates the candidates decides:

1. A measure of AI itself is preferred to a measure of an input to AI.
2. Quality of evidence, in this order: official statistics and probability-sample surveys; platform, administrative or measurement data; patent and publication data; expert-coded or curated data and research estimates; compilations of other sources and composite indices; opt-in or panel surveys.
3. Coverage: first the coverage route (A before B, C, E and F), then the number of countries and the share of AI activity covered.
4. Length of the time series.
5. Recency of the last year.
6. Licence: GAID licence groups 1 to 3 are preferred to groups 4 and 5 (codebook, Section 7).

A question may be answered by an indicator from an opt-in survey only when no eligible measure of better evidence answers it. Such a chart states that the sample may not represent the national population.

The questions stay the same from wave to wave unless Jason Hung changes them, so that readers find the same indicators each year. For each new wave the candidates are ranked again, and the indicator answering a question changes only when a better-ranked measure appears.

## 5. Result for wave 2, version 1

The approved list has 87 indicators, made from 96 metrics (0.4 percent of the 24,648 source-metric pairs) from 64 of the 126 sources. The indicators cover all 22 domains of the codebook. Their median coverage is 97 countries. 40 have a time series of five years or more, and 82 have data for 2024 or later. By kind of source, 15 come from status lists, 14 from expert-coded or curated datasets, 12 from compilations of other sources, 11 from composite indices, 9 from official statistics, 8 from platform, administrative or measurement data, 6 from opt-in or panel surveys, 6 from patent and publication data, 5 from research estimates and 1 from a probability-sample survey. In the draft of 89 indicators, 47 had breakdowns in wave 2 that become options on their chart (G2); this count was found by matching metric names within each source and will be confirmed indicator by indicator for the 87 in the registry build.

Jason Hung dropped two draft indicators on 21 December 2026 because each had data for only two countries: W2-025, newly funded AI companies (AI Index), and W2-054, data centre electricity in the United States and China (IEA). They are kept in registry/indicators_w2v1_dropped.csv. Indicator IDs are not renumbered, so W2-025 and W2-054 are unused.

Five indicators were first placed in another domain and were moved to the domain the codebook gives them: data centre electricity (IEA, later dropped) to Energy and environment; the US AI Diffusion Framework list to Policy and regulation; top AI authors and inventors (AI Index) to Talent and education; developers using AI tools (Stack Overflow) to Adoption; the OURdata Index (OECD) to Public sector AI.

The list is in registry/indicators_w2v1.csv, with the exact metric name of each indicator. Every name was checked against gaid_w2_v1_metric_dictionary.csv and all match. A metric name ending in an asterisk denotes all metrics that begin with that text, used where one measure is published as one metric per period, edition or answer.

Number of indicators by domain:

| Domain | Indicators |
|---|---|
| Adoption | 7 |
| International cooperation | 6 |
| Policy and regulation | 6 |
| Public opinion | 5 |
| Investment | 4 |
| Compute infrastructure | 5 |
| Public sector AI | 5 |
| Digital foundations | 4 |
| Data governance | 4 |
| Composite indices | 4 |
| Energy and environment | 3 |
| Models and benchmarks | 4 |
| Labour | 4 |
| Military AI | 4 |
| Talent and education | 4 |
| Semiconductors and supply chain | 3 |
| Patents | 3 |
| Responsible AI | 3 |
| Trade | 3 |
| Inclusion | 2 |
| Open source and developers | 2 |
| Research | 2 |
| Total | 87 |

The approved indicators and their questions:

| ID | Domain | Question | Source | Countries | Years |
|---|---|---|---|---|---|
| W2-001 | Adoption | What share of developers use AI tools in their work? | Stack Overflow (Stack Exchange Inc.) | 108 | 2023 to 2025 |
| W2-002 | Adoption | What share of the working-age population uses AI? | Microsoft AI Economy Institute - AI Diffusion Report | 147 | 2025 to 2026 |
| W2-003 | Adoption | How intensively do people in each country use ChatGPT? | OpenAI | 173 | 2025 to 2026 |
| W2-004 | Adoption | What share of people use AI chatbots for news? | Reuters Institute for the Study of Journalism, University of Oxford | 43 | 2026 |
| W2-005 | Adoption | What share of people use generative AI tools? | Eurostat | 35 | 2025 |
| W2-006 | Adoption | What share of businesses use AI? | OECD.ai | 38 | 2017 to 2025 |
| W2-007 | Adoption | How intensively do people in each country use Claude, relative to population? | Anthropic | 121 | 2026 |
| W2-008 | International cooperation | Which countries adhere to the OECD AI Principles? | Organisation for Economic Co-operation and Development (OECD) | 46 | 2026 |
| W2-009 | International cooperation | How did countries vote on the UN International Day of Safe, Secure and Trustworthy AI? | United Nations (UN Dag Hammarskjöld Library) | 193 | 2026 |
| W2-010 | International cooperation | Which countries signed the Paris AI Action Summit statement? | Élysée (Presidency of the French Republic) | 63 | 2025 |
| W2-011 | International cooperation | Which countries endorsed the Bletchley Declaration? | UK Government (GOV.UK) | 29 | 2023 to 2024 |
| W2-012 | International cooperation | Which countries belong to the international network of AI safety institutes? | AI Security Institute (UK), blog post | 9 | 2026 |
| W2-013 | International cooperation | Which countries belong to the Hiroshima AI Process Friends Group? | Hiroshima AI Process (Ministry of Internal Affairs and Communications, Japan) | 69 | 2026 |
| W2-014 | Policy and regulation | How well do national AI policies reflect democratic values? | Center for AI and Digital Policy (CAIDP) | 90 | 2026 |
| W2-015 | Policy and regulation | Which countries have a national AI strategy? | Stanford Institute for Human-Centered AI (HAI), AI Index | 188 | 2019 to 2025 |
| W2-016 | Policy and regulation | Which countries receive AI chip exports from the United States without licence limits? | US Department of Commerce, Bureau of Industry and Security (BIS) | 19 | 2025 |
| W2-017 | Policy and regulation | How far has each country implemented AI regulation? | AI Regulation Map (GitHub repository riadeane/airegulationmap) | 196 | 2026 |
| W2-018 | Policy and regulation | How many AI-related bills have become law? | Stanford Institute for Human-Centered AI (HAI), AI Index | 14 | 2025 |
| W2-019 | Policy and regulation | How many AI policy initiatives has each government reported? | OECD and European Commission (STIP Compass) | 65 | 2017 to 2025 |
| W2-020 | Public opinion | Do AI products make people nervous? | Ipsos | 32 | 2023 to 2026 |
| W2-021 | Public opinion | How willing are people to trust AI systems? | University of Melbourne and KPMG | 47 | 2025 |
| W2-022 | Public opinion | Do people think AI regulation is needed? | University of Melbourne and KPMG | 47 | 2025 |
| W2-023 | Public opinion | Do people think AI products have more benefits than drawbacks? | Ipsos | 32 | 2023 to 2026 |
| W2-024 | Public opinion | Do people expect AI to help or harm people? | Lloyd’s Register Foundation (fieldwork by Gallup) | 144 | 2019 to 2021 |
| W2-026 | Investment | How much private investment flows into AI companies in each country? | Emerging Technology Observatory (CSET, Georgetown University) | 123 | 2016 to 2026 |
| W2-027 | Investment | How many AI firms valued at USD 500 million or more are headquartered in each country? | Bank for International Settlements (BIS) | 83 | 2025 |
| W2-028 | Investment | How attractive is each country for AI investment? | Agence française de développement (AFD) | 193 | 2026 |
| W2-029 | Investment | How many AI start-ups operate in African countries? | Harvard Dataverse deposit (AI Startups in Africa) | 22 | 2022 to 2026 |
| W2-030 | Compute infrastructure | Where have hyperscale cloud providers built availability zones? | Digital Economic Security Lab (DIESL), Aalto University | 45 | 2006 to 2025 |
| W2-031 | Compute infrastructure | How much AI computing capacity has each country imported? | Epoch AI - AI chip imports | 215 | 2022 to 2026 |
| W2-032 | Compute infrastructure | How many data centres does each country have? | Stanford Institute for Human-Centered AI (HAI), AI Index | 97 | 2025 |
| W2-033 | Compute infrastructure | How much AI supercomputing capacity is operational in each country? | Epoch AI | 33 | 2010 to 2026 |
| W2-034 | Compute infrastructure | What share of the world’s top supercomputing performance does each country hold? | TOP500 | 58 | 1993 to 2026 |
| W2-035 | Public sector AI | How open, useful and reusable is government data? | OECD - Government at a Glance 2025 | 44 | 2022 to 2025 |
| W2-036 | Public sector AI | How many public-sector AI use cases are recorded in European countries? | European Commission, Joint Research Centre (JRC) | 37 | 2026 |
| W2-037 | Public sector AI | How developed is each country’s e-government? | UN Department of Economic and Social Affairs (UN DESA) | 194 | 2026 |
| W2-038 | Public sector AI | Which governments use AI for public surveillance? | Carnegie Endowment for International Peace (dataset on Mendeley Data) | 97 | 2022 |
| W2-039 | Public sector AI | How mature is each government’s use of digital technology? | World Bank | 198 | 2020 to 2025 |
| W2-040 | Digital foundations | How many fixed broadband subscriptions are there per 100 people? | World Bank - World Development Indicators | 208 | 1998 to 2024 |
| W2-041 | Digital foundations | How many internet exchange points does each country have? | Packet Clearing House (PCH) | 161 | 2026 |
| W2-042 | Digital foundations | How developed is each country’s ICT infrastructure and use? | International Telecommunication Union (ITU) | 159 | 2026 |
| W2-043 | Digital foundations | How fast is each country’s internet? | Measurement Lab (M-Lab) | 221 | 2009 to 2026 |
| W2-044 | Data governance | Which countries have data protection laws? | UN Trade and Development (UNCTAD) | 193 | 2026 |
| W2-045 | Data governance | Which countries does the EU recognise as protecting personal data adequately? | European Commission | 16 | 2000 to 2026 |
| W2-046 | Data governance | Which African countries have ratified the Malabo Convention? | African Union Commission | 20 | 2016 to 2025 |
| W2-047 | Data governance | Which countries are members of the Global Cross-Border Privacy Rules Forum? | Global Cross-Border Privacy Rules (CBPR) Forum | 9 | 2026 |
| W2-048 | Composite indices | How prepared is each country for AI? | International Monetary Fund (IMF) | 165 | 2023 |
| W2-049 | Composite indices | How innovative is each country’s economy? | World Intellectual Property Organization (WIPO) | 139 | 2026 |
| W2-050 | Composite indices | How developed is the digital economy in Arab countries? | Arab Federation for Digital Economy (Council of Arab Economic Unity) | 22 | 2024 to 2026 |
| W2-051 | Composite indices | How advanced is AI in Latin American countries? | Centro Nacional de Inteligencia Artificial (CENIA) and ECLAC (CEPAL) | 20 | 2026 |
| W2-052 | Energy and environment | How much electricity does each country consume? | Ember | 209 | 1985 to 2025 |
| W2-053 | Energy and environment | How carbon-intensive is each country’s electricity? | Ember | 209 | 1985 to 2025 |
| W2-055 | Energy and environment | What share of each country’s electricity comes from clean sources? | Ember | 209 | 1985 to 2025 |
| W2-056 | Models and benchmarks | How many open-weight AI models does each country publish? | Epoch AI | 39 | 2008 to 2026 |
| W2-057 | Models and benchmarks | How many notable AI models are developed in each country? | Epoch AI | 34 | 1950 to 2026 |
| W2-058 | Models and benchmarks | How many large-scale AI models (above 1e23 FLOP) does each country publish? | Epoch AI | 20 | 2019 to 2026 |
| W2-059 | Models and benchmarks | How much compute was used to train each country’s largest model? | Epoch AI | 42 | 1950 to 2026 |
| W2-060 | Labour | What share of job postings mention AI? | Indeed Hiring Lab - AI Tracker | 9 | 2019 to 2026 |
| W2-061 | Labour | How widespread are AI engineering skills among workers? | Stanford Institute for Human-Centered AI (HAI), AI Index | 47 | 2016 to 2025 |
| W2-062 | Labour | How exposed are workers in each country to generative AI? | The Jagged Global Economy project (arXiv 2607.05404) | 141 | 2009 to 2025 |
| W2-063 | Labour | Do countries gain or lose AI talent through migration? | Stanford Institute for Human-Centered AI (HAI), AI Index | 50 | 2021 to 2025 |
| W2-064 | Military AI | Which countries support a treaty on autonomous weapons? | Automated Decision Research (Stop Killer Robots) | 195 | 2026 |
| W2-065 | Military AI | How did countries vote on the UN resolution on AI in the military domain? | United Nations (UN Dag Hammarskjöld Library) | 193 | 2024 |
| W2-066 | Military AI | Which countries endorsed the REAIM 2026 declaration on military AI? | Ministry of Foreign Affairs, European Union and Cooperation of Spain | 45 | 2026 |
| W2-067 | Military AI | How did countries vote on the 2025 UN resolution on lethal autonomous weapons? | United Nations (UN Dag Hammarskjöld Library) | 193 | 2025 |
| W2-068 | Talent and education | What share of adults can write a computer program? | International Telecommunication Union (ITU) | 102 | 2011 to 2024 |
| W2-069 | Talent and education | What share of tertiary graduates study ICT? | UNESCO Institute for Statistics | 164 | 1998 to 2026 |
| W2-070 | Talent and education | How many top AI authors and inventors does each country have? | Stanford Institute for Human-Centered AI (HAI), AI Index | 21 | 2025 |
| W2-071 | Talent and education | What share of employment is in ICT specialist jobs? | Eurostat | 36 | 2004 to 2025 |
| W2-072 | Semiconductors and supply chain | Which countries export processor chips? | CEPII | 219 | 2022 to 2024 |
| W2-073 | Semiconductors and supply chain | Which countries take part in the Wassenaar export-control arrangement? | Wassenaar Arrangement Secretariat | 42 | 2026 |
| W2-074 | Semiconductors and supply chain | Which countries import processor chips? | CEPII | 223 | 2022 to 2024 |
| W2-075 | Patents | How many AI patent applications does each country file? | OECD - Patents by technology | 100 | 1978 to 2023 |
| W2-076 | Patents | How many generative AI patent families come from each country? | World Intellectual Property Organization (WIPO) | 7 | 2023 |
| W2-077 | Patents | How many AI patents are granted to each country? | Emerging Technology Observatory (CSET, Georgetown University) | 65 | 2016 to 2026 |
| W2-078 | Responsible AI | How well do countries protect against AI bias and discrimination? | Stanford Institute for Human-Centered AI (HAI), AI Index | 138 | 2024 |
| W2-079 | Responsible AI | How well do countries protect data and privacy in AI? | Stanford Institute for Human-Centered AI (HAI), AI Index | 138 | 2024 |
| W2-080 | Responsible AI | How many AI incidents and controversies are recorded in each country? | AIAAIC (AI, Algorithmic and Automation Incidents and Controversies) | 121 | 2009 to 2026 |
| W2-081 | Trade | How important are ICT services in each country’s exports? | World Bank - World Development Indicators | 190 | 1960 to 2025 |
| W2-082 | Trade | How important are ICT goods in each country’s exports? | World Bank - World Development Indicators | 191 | 2000 to 2024 |
| W2-083 | Trade | How restrictive is each country towards trade in digital services? | OECD - Digital Services Trade Restrictiveness Index | 128 | 2014 to 2025 |
| W2-084 | Inclusion | How large is the gender gap in internet use? | Digital Gender Gaps project (digitalgendergaps.org) | 213 | 2015 to 2026 |
| W2-085 | Inclusion | How large is the gender gap in mobile phone ownership? | Digital Gender Gaps project (digitalgendergaps.org) | 214 | 2015 to 2026 |
| W2-086 | Open source and developers | How many developers work on AI repositories in each country? | GitHub Innovation Graph | 60 | 2020 to 2026 |
| W2-087 | Open source and developers | How many software developers are active on GitHub in each country? | GitHub Innovation Graph | 231 | 2020 to 2026 |
| W2-088 | Research | How often is each country’s AI research cited? | Emerging Technology Observatory (CSET, Georgetown University) | 191 | 2016 to 2026 |
| W2-089 | Research | How many AI research works does each country produce? | OpenAlex | 208 | 2000 to 2025 |

## 6. What happens to the metrics that are not selected

No metric is deleted. Every metric remains in the GAID dataset on Harvard Dataverse, which the Observatory links from every chart and from its download page. At launch the Observatory presents only the selected indicators: the country pages show the selected indicators only, and there is no catalogue page for the other metrics. Breakdowns of a selected measure appear as options on its chart (G2). A searchable catalogue of all metrics may be added in a later release.

## 7. Known limits of the selection

- Some indicators cover few countries by design: generative AI patent families 7, AI job postings 9, the network of AI safety institutes 9 and Global CBPR Forum membership 9. Each qualifies through Route B or Route E, and its chart states its coverage.
- Six indicators come from opt-in or panel survey samples.
- The questions are a judgement. Section 4 makes the choice between candidate measures reproducible, but not the choice of questions, which rests with Jason Hung.

## 8. Reproducing the selection

- code/shortlist_w2v1.py checks every indicator’s metric name against the metric dictionary and writes the registry counts.
- code/coverage_routes_g3.py computes the AI activity weight and the coverage routes of gate G3 for every metric. Its tier output belongs to the rejected first version of the rule (Section 1) and must not be used; only its coverage computation is current.
- Inputs: the gaid_w2_v1 package from Harvard Dataverse and the World Bank country classification (registry/inputs/wb_class.csv). Run each script with Python 3 and pandas and pyarrow installed.
