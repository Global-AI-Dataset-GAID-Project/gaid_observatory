# GAID Observatory: how indicators are selected

The Global AI Dataset (GAID) Observatory shows charts from GAID, a dataset on artificial intelligence (AI) across countries. GAID is released in waves, and each wave is a new compilation of country-level data on AI. The 87 indicators on the GAID Observatory were selected from wave 2, version 1, which was released on 3 December 2026 (Hung, 2026).

## 1. Why the Observatory selects indicators

Wave 2, version 1 of GAID holds 4,833,438 values from 126 sources for 250 countries and territories between 1946 and 2026 (Hung, 2026). The values belong to 24,622 metrics. The share of women who can write a computer program is one metric, and the share of men who can write a computer program is another metric.

Many metrics in GAID give the results of the same measure for different groups of people or enterprises. Eurostat, the statistical office of the European Union (EU), accounts for 9,438 metrics on how enterprises use AI, because Eurostat publishes results for each industry, each enterprise size and each AI technology. The GAID Observatory selects 87 indicators and shows each indicator in one chart. Where GAID has results by sex, age or another group for an indicator, a visitor can choose the group on the chart. All 24,622 metrics can be downloaded from [Harvard Dataverse](https://doi.org/10.7910/DVN/CO99MB), a public repository for research data.

## 2. Definitions

- **Metric**: one series of values in GAID, such as the share of women who can write a computer program.
- **Measure**: a quantity that a source can publish for several groups, such as the share of adults who can write a computer program.
- **Breakdown**: the results of a measure by group, such as the results by sex, age, education or enterprise size.
- **Indicator**: a measure selected for the Observatory and shown in one chart.
- **Topic**: one of the 22 subjects under which the Observatory lists the indicators, such as Adoption, Labour or Trade.

## 3. Step 1: Which measures are eligible

A measure is eligible for the Observatory only if the measure meets all five conditions below.

**The measure describes a country.** Sample sizes, margins of error and the number of days with data describe the quality of a result, so these numbers are not eligible as indicators. On some charts, a visitor can read the sample size or the range of an estimate by pointing at a value.

**Each measure has one chart.** The chart opens on the result for the whole population, for all enterprises or for the overall score of an index, so that a visitor compares countries on the same basis. The breakdowns of the measure are options on the same chart. A difference between two groups has its own chart only when the difference is the subject of the question, as in the gender gap in internet use.

**Enough countries have data.** The measure passes at least one of the five tests in the table below. The seven regions in the table are the regions into which the World Bank groups countries (World Bank, 2026).

| Test | Countries with data | Reason for the test |
|---|---|---|
| Many countries | 50 or more countries in at least four of the seven World Bank regions | The measure compares countries across the world. |
| High AI activity | Two or more countries that account for at least 29.98 percent of global AI activity, which is the share of the United States and China combined | Some measures exist for only a few countries, but the few countries account for a large share of global AI activity. |
| Official data | 20 or more countries with official statistics, a survey of a random sample of the population, or an index published by an intergovernmental organisation such as the World Bank | The EU and the Organisation for Economic Co-operation and Development (OECD) publish data mostly for their own members, and each organisation has fewer than 50 members. |
| List of countries | Any number of countries that signed, joined, voted on or adopted an agreement or a law | A list names only the countries concerned, so a short list does not mean that data are missing. The chart marks every other country as not listed and never as zero. |
| One region | 20 or more countries, with at least half of the countries in one World Bank region | The measure compares the countries of one part of the world, such as Africa, the Arab region or Latin America. |

Global AI activity in the test “High AI activity” is an estimate made for the Observatory. The estimate for each country is the mean of a research share and a developer share. The research share is the country’s percentage of the research works on AI from 2021 to 2025 in OpenAlex, a catalogue of research publications (OpenAlex, 2026). A research work with authors in several countries counts once for each country. The developer share is the country’s percentage of the developers who uploaded code to GitHub, a website on which developers store and share code, in an average quarter of 2025 (GitHub Innovation Graph, 2026).

The United States accounts for 16.1 percent of global AI activity, China for 13.9 percent and India for 10.6 percent. The seven countries of the Group of Seven (G7) account for 32.0 percent, the 38 members of the OECD for 48.5 percent and the 27 members of the EU for 16.1 percent. Imports of AI chips are not part of the estimate, because Epoch AI, a research organisation that collects data on AI, publishes one total for the EU and no value for Germany, France, Italy or the Netherlands (Epoch AI, 2026).

**The data are recent.** The latest year with data is no more than five years before the release of the wave. For wave 2, released in 2026, the latest year with data must be 2021 or later.

**One version of each measure is used.** Some sources publish the same measure in several versions, such as in national currency and in US dollars (USD). The Observatory uses values in USD, and values adjusted for inflation where the source publishes such values. For patents, the Observatory uses the patent office with data for the most countries, the year of the patent application and the country of the applicant. Where a source publishes several editions and does not state that the editions are comparable, the chart opens on the latest edition, and a visitor can choose an earlier edition on the same chart.

## 4. Step 2: One measure for each question

Each of the 22 topics has between two and seven questions about countries, such as “What share of businesses use AI?”. One indicator answers each question. When several eligible measures answer the same question, the measures are compared on the six points below, in order. The first point on which the measures differ decides which measure is selected.

1. A measure of AI is preferred to a measure of something that AI needs, such as electricity or internet access.
2. A measure with stronger evidence is preferred to a measure with weaker evidence. Official statistics and surveys of a random sample of the population are the strongest evidence. Records of online platforms, public authorities and measuring instruments come second, records of patents and research publications come third, and datasets and estimates by experts come fourth. Collections of data from other sources and indices that combine several measures come fifth. Surveys of volunteers or of members of a survey panel are the weakest evidence.
3. A measure that passes the test “Many countries” in Step 1 is preferred to a measure that passes only one of the other four tests. Between two measures that pass the same test, the measure with data for more countries and a larger share of global AI activity is preferred.
4. A measure with data for a longer period is preferred.
5. A measure with more recent data is preferred.
6. A measure whose data visitors can download from the Observatory is preferred to a measure whose data visitors can only view on the Observatory because of the terms of the source.

A survey of volunteers or of members of a survey panel may not represent the population of a country. The Observatory uses such a survey only when no eligible measure with stronger evidence answers the question, and the chart states that the survey may not represent the population.

The questions stay the same in each new wave, so that visitors can compare the answers in one wave with the answers in the next wave. The measures are compared again for each new wave, and the measure that answers a question changes only when a better measure on the six points becomes available.

## 5. The 87 selected indicators

The 87 indicators come from 64 of the 126 sources in GAID. Half of the indicators have data for 97 or more countries. Of the 87 indicators, 82 have data for 2024 or later, and 40 have data over a period of five years or more.

**Number of indicators by kind of source**

| Kind of source | Indicators |
|---|---|
| Lists of countries that signed, joined, voted on or adopted an agreement or a law | 15 |
| Datasets that experts built from documents and other records | 14 |
| Collections of data from other sources | 12 |
| Indices that combine several measures into one score | 11 |
| Official statistics | 9 |
| Records of online platforms, public authorities and measuring instruments | 8 |
| Surveys of volunteers or of members of a survey panel | 6 |
| Records of patents and research publications | 6 |
| Estimates by researchers | 5 |
| Surveys of a random sample of the population | 1 |
| Total | 87 |

**Number of indicators by topic**

| Topic | Indicators |
|---|---|
| Adoption | 7 |
| International cooperation | 6 |
| Policy and regulation | 6 |
| Compute infrastructure | 5 |
| Public opinion | 5 |
| Public sector AI | 5 |
| Composite indices | 4 |
| Data governance | 4 |
| Digital foundations | 4 |
| Investment | 4 |
| Labour | 4 |
| Military AI | 4 |
| Models and benchmarks | 4 |
| Talent and education | 4 |
| Energy and environment | 3 |
| Patents | 3 |
| Responsible AI | 3 |
| Semiconductors and supply chain | 3 |
| Trade | 3 |
| Inclusion | 2 |
| Open source and developers | 2 |
| Research | 2 |
| Total | 87 |

**The 87 questions and the source that answers each question**

The column “Countries” gives the number of countries and territories with data, and the column “Years” gives the first and the last year with data. Some questions and source names in the table contain the abbreviations of the United Nations (UN), of information and communication technology (ICT), of science, technology and innovation policy (STIP) and of the international summits on Responsible AI in the Military Domain (REAIM).

| Topic | Question | Source | Countries | Years |
|---|---|---|---|---|
| Adoption | What share of developers use AI tools in their work? | Stack Overflow, Developer Survey | 108 | 2023 to 2025 |
| Adoption | What share of the working-age population uses AI? | Microsoft AI Economy Institute, AI Diffusion Report | 147 | 2025 to 2026 |
| Adoption | How intensively do people in each country use ChatGPT? | OpenAI | 173 | 2025 to 2026 |
| Adoption | What share of people use AI chatbots for news? | Reuters Institute for the Study of Journalism, University of Oxford | 43 | 2026 |
| Adoption | What share of people use generative AI tools? | Eurostat | 35 | 2025 |
| Adoption | What share of businesses use AI? | OECD.AI Policy Observatory | 38 | 2017 to 2025 |
| Adoption | How intensively do people in each country use Claude, relative to population? | Anthropic | 121 | 2026 |
| International cooperation | Which countries adhere to the OECD AI Principles? | OECD | 46 | 2026 |
| International cooperation | How did countries vote on the UN International Day of Safe, Secure and Trustworthy AI? | UN Digital Library | 193 | 2026 |
| International cooperation | Which countries signed the Paris AI Action Summit statement? | Élysée, office of the President of France | 63 | 2025 |
| International cooperation | Which countries endorsed the Bletchley Declaration? | Government of the United Kingdom | 29 | 2023 to 2024 |
| International cooperation | Which countries belong to the international network of AI safety institutes? | AI Security Institute, United Kingdom | 9 | 2026 |
| International cooperation | Which countries belong to the Hiroshima AI Process Friends Group? | Hiroshima AI Process, Ministry of Internal Affairs and Communications of Japan | 69 | 2026 |
| Policy and regulation | How well do national AI policies reflect democratic values? | Center for AI and Digital Policy (CAIDP) | 90 | 2026 |
| Policy and regulation | Which countries have a national AI strategy? | Stanford Institute for Human-Centered AI, AI Index | 188 | 2019 to 2025 |
| Policy and regulation | Which countries receive AI chip exports from the United States without licence limits? | Bureau of Industry and Security, United States Department of Commerce | 19 | 2025 |
| Policy and regulation | How far has each country implemented AI regulation? | AI Regulation Map | 196 | 2026 |
| Policy and regulation | How many AI-related bills have become law? | Stanford Institute for Human-Centered AI, AI Index | 14 | 2025 |
| Policy and regulation | How many AI policy initiatives has each government reported? | OECD and European Commission, STIP Compass | 65 | 2017 to 2025 |
| Public opinion | Do AI products make people nervous? | Ipsos | 32 | 2023 to 2026 |
| Public opinion | How willing are people to trust AI systems? | University of Melbourne and KPMG | 47 | 2025 |
| Public opinion | Do people think AI regulation is needed? | University of Melbourne and KPMG | 47 | 2025 |
| Public opinion | Do people think AI products have more benefits than drawbacks? | Ipsos | 32 | 2023 to 2026 |
| Public opinion | Do people expect AI to help or harm people? | Lloyd’s Register Foundation, World Risk Poll | 144 | 2019 to 2021 |
| Investment | How much private investment flows into AI companies in each country? | Emerging Technology Observatory, Georgetown University | 123 | 2016 to 2026 |
| Investment | How many AI firms valued at USD 500 million or more are headquartered in each country? | Bank for International Settlements (BIS) | 83 | 2025 |
| Investment | How attractive is each country for AI investment? | Agence française de développement (AFD) | 193 | 2026 |
| Investment | How many AI start-ups operate in African countries? | AI Startups in Africa dataset, Harvard Dataverse | 22 | 2022 to 2026 |
| Compute infrastructure | Where have hyperscale cloud providers built availability zones? | Digital Economic Security Lab (DIESL), Aalto University | 45 | 2006 to 2025 |
| Compute infrastructure | How much AI computing capacity has each country imported? | Epoch AI | 215 | 2022 to 2026 |
| Compute infrastructure | How many data centres does each country have? | Stanford Institute for Human-Centered AI, AI Index | 97 | 2025 |
| Compute infrastructure | How much AI supercomputing capacity is operational in each country? | Epoch AI | 33 | 2010 to 2026 |
| Compute infrastructure | What share of the world’s top supercomputing performance does each country hold? | TOP500 | 58 | 1993 to 2026 |
| Public sector AI | How open, useful and reusable is government data? | OECD, Government at a Glance 2025 | 44 | 2022 to 2025 |
| Public sector AI | How many public-sector AI use cases are recorded in European countries? | Joint Research Centre, European Commission | 37 | 2026 |
| Public sector AI | How developed is each country’s e-government? | UN Department of Economic and Social Affairs | 194 | 2026 |
| Public sector AI | Which governments use AI for public surveillance? | Carnegie Endowment for International Peace | 97 | 2022 |
| Public sector AI | How mature is each government’s use of digital technology? | World Bank | 198 | 2020 to 2025 |
| Digital foundations | How many fixed broadband subscriptions are there per 100 people? | World Bank, World Development Indicators | 208 | 1998 to 2024 |
| Digital foundations | How many internet exchange points does each country have? | Packet Clearing House (PCH) | 161 | 2026 |
| Digital foundations | How developed is each country’s ICT infrastructure and use? | International Telecommunication Union (ITU) | 159 | 2026 |
| Digital foundations | How fast is each country’s internet? | Measurement Lab (M-Lab) | 221 | 2009 to 2026 |
| Data governance | Which countries have data protection laws? | UN Trade and Development (UNCTAD) | 193 | 2026 |
| Data governance | Which countries does the EU recognise as protecting personal data adequately? | European Commission | 16 | 2000 to 2026 |
| Data governance | Which African countries have ratified the Malabo Convention? | African Union Commission | 20 | 2016 to 2025 |
| Data governance | Which countries are members of the Global Cross-Border Privacy Rules (CBPR) Forum? | Global CBPR Forum | 9 | 2026 |
| Composite indices | How prepared is each country for AI? | International Monetary Fund (IMF) | 165 | 2023 |
| Composite indices | How innovative is each country’s economy? | World Intellectual Property Organization (WIPO) | 139 | 2026 |
| Composite indices | How developed is the digital economy in Arab countries? | Arab Federation for Digital Economy | 22 | 2024 to 2026 |
| Composite indices | How advanced is AI in Latin American countries? | National Center for Artificial Intelligence of Chile (CENIA) and Economic Commission for Latin America and the Caribbean (ECLAC) | 20 | 2026 |
| Energy and environment | How much electricity does each country consume? | Ember | 209 | 1985 to 2025 |
| Energy and environment | How carbon-intensive is each country’s electricity? | Ember | 209 | 1985 to 2025 |
| Energy and environment | What share of each country’s electricity comes from clean sources? | Ember | 209 | 1985 to 2025 |
| Models and benchmarks | How many open-weight AI models does each country publish? | Epoch AI | 39 | 2008 to 2026 |
| Models and benchmarks | How many notable AI models are developed in each country? | Epoch AI | 34 | 1950 to 2026 |
| Models and benchmarks | How many large-scale AI models does each country publish? | Epoch AI | 20 | 2019 to 2026 |
| Models and benchmarks | How much compute was used to train each country’s largest model? | Epoch AI | 42 | 1950 to 2026 |
| Labour | What share of job postings mention AI? | Indeed Hiring Lab, AI Tracker | 9 | 2019 to 2026 |
| Labour | How widespread are AI engineering skills among workers? | Stanford Institute for Human-Centered AI, AI Index | 47 | 2016 to 2025 |
| Labour | How exposed are workers in each country to generative AI? | The Jagged Global Economy project | 141 | 2009 to 2025 |
| Labour | Do countries gain or lose AI talent through migration? | Stanford Institute for Human-Centered AI, AI Index | 50 | 2021 to 2025 |
| Military AI | Which countries support a treaty on autonomous weapons? | Automated Decision Research, Stop Killer Robots | 195 | 2026 |
| Military AI | How did countries vote on the UN resolution on AI in the military domain? | UN Digital Library | 193 | 2024 |
| Military AI | Which countries endorsed the REAIM 2026 declaration on military AI? | Government of Spain | 45 | 2026 |
| Military AI | How did countries vote on the 2025 UN resolution on lethal autonomous weapons? | UN Digital Library | 193 | 2025 |
| Talent and education | What share of adults can write a computer program? | ITU | 102 | 2011 to 2024 |
| Talent and education | What share of tertiary graduates study ICT? | UNESCO Institute for Statistics | 164 | 1998 to 2026 |
| Talent and education | How many top AI authors and inventors does each country have? | Stanford Institute for Human-Centered AI, AI Index | 21 | 2025 |
| Talent and education | What share of employment is in ICT specialist jobs? | Eurostat | 36 | 2004 to 2025 |
| Semiconductors and supply chain | Which countries export processor chips? | CEPII, French research centre on the world economy | 219 | 2022 to 2024 |
| Semiconductors and supply chain | Which countries take part in the Wassenaar export-control arrangement? | Wassenaar Arrangement Secretariat | 42 | 2026 |
| Semiconductors and supply chain | Which countries import processor chips? | CEPII, French research centre on the world economy | 223 | 2022 to 2024 |
| Patents | How many AI patent applications does each country file? | OECD, Patents by technology | 100 | 1978 to 2023 |
| Patents | How many generative AI patent families come from each country? | WIPO | 7 | 2023 |
| Patents | How many AI patents are granted to each country? | Emerging Technology Observatory, Georgetown University | 65 | 2016 to 2026 |
| Responsible AI | How well do countries protect against AI bias and discrimination? | Stanford Institute for Human-Centered AI, AI Index | 138 | 2024 |
| Responsible AI | How well do countries protect data and privacy in AI? | Stanford Institute for Human-Centered AI, AI Index | 138 | 2024 |
| Responsible AI | How many AI incidents and controversies are recorded in each country? | AI, Algorithmic and Automation Incidents and Controversies (AIAAIC) | 121 | 2009 to 2026 |
| Trade | How important are ICT services in each country’s exports? | World Bank, World Development Indicators | 190 | 1960 to 2025 |
| Trade | How important are ICT goods in each country’s exports? | World Bank, World Development Indicators | 191 | 2000 to 2024 |
| Trade | How restrictive is each country towards trade in digital services? | OECD, Digital Services Trade Restrictiveness Index | 128 | 2014 to 2025 |
| Inclusion | How large is the gender gap in internet use? | Digital Gender Gaps project | 213 | 2015 to 2026 |
| Inclusion | How large is the gender gap in mobile phone ownership? | Digital Gender Gaps project | 214 | 2015 to 2026 |
| Open source and developers | How many developers work on AI repositories in each country? | GitHub Innovation Graph | 60 | 2020 to 2026 |
| Open source and developers | How many software developers are active on GitHub in each country? | GitHub Innovation Graph | 231 | 2020 to 2026 |
| Research | How often is each country’s AI research cited? | Emerging Technology Observatory, Georgetown University | 191 | 2016 to 2026 |
| Research | How many AI research works does each country produce? | OpenAlex | 208 | 2000 to 2025 |

## 6. What happens to the metrics that are not selected

The metrics that are not selected stay in the GAID dataset on Harvard Dataverse. Every chart page and the [Data page](/download/) link to the dataset.

## 7. Known limits of the selection

- Four indicators have data for fewer than ten countries. WIPO counts generative AI patent families, meaning groups of patent applications for the same invention, for seven countries. The Indeed Hiring Lab, the research team of the job website Indeed, measures the share of job postings that mention AI in nine countries. The international network of AI safety institutes has members from nine countries, and the Global CBPR Forum has nine members.
- Six indicators come from surveys of volunteers or of members of a survey panel, so the results may not represent the population of each country.
- The choice of the 87 questions is the judgement of Jason Hung, and another researcher could choose other questions.

## 8. Data and code

The GAID dataset is on [Harvard Dataverse](https://doi.org/10.7910/DVN/CO99MB) (Hung, 2026). The code of the Observatory and the list of the 87 indicators, with the exact name of each metric in GAID, are in a [public repository on GitHub](https://github.com/Global-AI-Dataset-GAID-Project/gaid_observatory).

## References

Epoch AI (2026). *Data on AI chip imports (update of 2026-11-12)* [Data set]. <https://epoch.ai/data/ai-chip-imports>

GitHub Innovation Graph (2026). *GitHub Innovation Graph (developers, pushes, organisations, repositories, AI topics)* [Data set]. <https://github.com/github/innovationgraph/tree/main/data>

Hung, J. (2026). *Global AI Dataset (GAID) dataset w2 v1, 1946–2026* (Version 1) [Data set]. Harvard Dataverse. <https://doi.org/10.7910/DVN/CO99MB>

OpenAlex (2026). *OpenAlex works grouped by author country and year* [Data set]. <https://api.openalex.org/works>

World Bank (2026). *World Bank country API* [Data set]. <https://api.worldbank.org/v2/country>
