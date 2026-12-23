"""NOTE: the domain in the list below is the first draft placement; five indicators were later moved to
the domain the GAID codebook gives them. registry/indicators_w2v1.csv (87 approved indicators; W2-025 and W2-054 were dropped on 21 December 2026 and are in registry/indicators_w2v1_dropped.csv, although list S below still contains them as the draft of 89) holds the codebook domain and is
the authoritative list.

Draft question-led shortlist for the GAID Observatory, wave 2 version 1.
Each row: domain, question, Source_ID, metric name (exact; a trailing '*' means all metrics with that prefix,
used where one measure is published as one metric per period or edition)."""
import sys
import pandas as pd

S = [
# Models and benchmarks
("models_benchmarks", "How many notable AI models are developed in each country?", "epoch_ai", "Notable AI models, number published"),
("models_benchmarks", "How many large-scale AI models (above 1e23 FLOP) does each country publish?", "epoch_ai", "Large-scale AI models (training compute above 1e23 FLOP), number published"),
("models_benchmarks", "How many open-weight AI models does each country publish?", "epoch_ai", "AI models with open weights, number published"),
("models_benchmarks", "How much compute was used to train each country's largest model?", "epoch_ai", "Largest training compute of a model published in the year (FLOP)"),
# Compute infrastructure
("compute_infrastructure", "How much AI computing capacity has each country imported?", "epoch_ai_chip_imports", "AI chip imports, compute capacity (H100e), cumulative since 2022 Q1"),
("compute_infrastructure", "How much AI supercomputing capacity is operational in each country?", "epoch_ai", "AI supercomputers operational at year end, H100-equivalents"),
("compute_infrastructure", "What share of the world's top supercomputing performance does each country hold?", "top500", "TOP500 November list: share of the list's total Rmax"),
("compute_infrastructure", "Where have hyperscale cloud providers built availability zones?", "diesl_repository", "DIESL cloud census: availability zones of nine hyperscale cloud providers (end of year)"),
("compute_infrastructure", "How many data centres does each country have?", "stanford_ai_index", "AI Index 2026 (fig. 1.3.1): number of data centres"),
("compute_infrastructure", "How much electricity do data centres use in the United States and China?", "iea_energy_ai", "Data center electricity consumption (TWh)"),
# Semiconductors and supply chain
("semiconductors_supply_chain", "Which countries export processor chips?", "cepii_baci", "BACI: Exports of HS 854231*"),
("semiconductors_supply_chain", "Which countries import processor chips?", "cepii_baci", "BACI: Imports of HS 854231*"),
("semiconductors_supply_chain", "Which countries take part in the Wassenaar export-control arrangement?", "wassenaar_participating_states", "Wassenaar Arrangement: participating state"),
("semiconductors_supply_chain", "Which countries receive AI chip exports from the United States without licence limits?", "us_ai_diffusion_tiers", "US AI Diffusion Framework: listed in paragraph (a) of Supplement No. 5 to Part 740 (AI authorisation countries)"),
# Energy and environment
("energy_environment", "How much electricity does each country consume?", "ember_yearly_electricity", "Ember electricity: demand"),
("energy_environment", "What share of each country's electricity comes from clean sources?", "ember_yearly_electricity", "Ember electricity: clean, share of generation"),
("energy_environment", "How carbon-intensive is each country's electricity?", "ember_yearly_electricity", "Ember electricity: total generation, emissions intensity"),
# Research
("research", "How many AI research works does each country produce?", "openalex_ai_publications", "OpenAlex: works with primary topic in subfield 1702 Artificial Intelligence (full counting)"),
("research", "How often is each country's AI research cited?", "cset_eto_cat", "Country Activity Tracker: Citations of AI research articles, all fields"),
("research", "How many top AI authors and inventors does each country have?", "stanford_ai_index", "AI Index 2026 (fig. 1.8.1): number of top AI authors and inventors (thousands)"),
# Patents
("patents", "How many AI patent applications does each country file?", "oecd_patents_ai", "Patent applications (European Patent Office, Application date, Applicant, Technologies related to artificial intelligence)"),
("patents", "How many AI patents are granted to each country?", "cset_eto_cat", "Country Activity Tracker: AI patents granted, all fields"),
("patents", "How many generative AI patent families come from each country?", "wipo_genai_landscape", "WIPO GenAI patent landscape: GenAI patent families: all GenAI (number)"),
# Open source and developers
("open_source_developers", "How many software developers are active on GitHub in each country?", "github_innovation_graph", "Developers who pushed code, quarterly average"),
("open_source_developers", "How many developers work on AI repositories in each country?", "github_innovation_graph", "Developers who pushed to repositories with the topic 'ai', quarterly average"),
("open_source_developers", "What share of developers use AI tools in their work?", "stackoverflow_dev_survey", "Stack Overflow Developer Survey: use AI tools in development (% of respondents)"),
# Investment
("investment", "How much private investment flows into AI companies in each country?", "cset_eto_cat", "Country Activity Tracker: Estimated private-market investment in AI companies (disclosed plus estimated undisclosed deals), all fields"),
("investment", "How many newly funded AI companies are there in each country?", "stanford_ai_index", "AI Index 2026 (fig. 4.2.14): newly funded AI companies"),
("investment", "How many AI firms valued at USD 500 million or more are headquartered in each country?", "bis_wp1343_ai_firms", "BIS WP1343 geography of AI firms: number of AI firms headquartered (valuation USD 500 million or more)"),
("investment", "How attractive is each country for AI investment?", "afd_aiipi", "AFD AI Investment Potential Index, 2026 edition: index score"),
("investment", "How many AI start-ups operate in African countries?", "ai_startups_africa", "AI startups in Africa: companies listed"),
# Adoption
("adoption", "What share of the working-age population uses AI?", "microsoft_ai_diffusion", "AI diffusion, share of the working-age population using AI*"),
("adoption", "How intensively do people in each country use Claude, relative to population?", "anthropic_economic_index", "Anthropic Economic Index (Claude.ai usage), May 2026: usage_per_capita_index"),
("adoption", "How intensively do people in each country use ChatGPT?", "openai_signals", "OpenAI Signals (consumer ChatGPT): rank of messages per person (1 = highest), last quarter of the year"),
("adoption", "What share of businesses use AI?", "oecd_ai", "Businesses using artificial intelligence (AI) (Total - all activities, 10 or more)"),
("adoption", "What share of people use generative AI tools?", "eurostat_isoc_ai_iaiu", "All individuals, Use of generative AI tools*[Percentage of individuals]"),
("adoption", "What share of people use AI chatbots for news?", "reuters_dnr_2026_ai_chatbots", "Reuters Institute DNR: use AI chatbots for news weekly (% of online sample)"),
# Labour
("labour", "How exposed are workers in each country to generative AI?", "jagged_global_economy", "Jagged Global Economy: national generative AI exposure (employment-weighted Gmyrek et al. scores), all workers"),
("labour", "What share of job postings mention AI?", "indeed_ai_tracker", "Share of job postings mentioning AI-related terms, annual mean"),
("labour", "Do countries gain or lose AI talent through migration?", "stanford_ai_index", "AI Index 2026 (fig. 4.4.24): net AI talent migration per 10,000 LinkedIn members (annual series)"),
("labour", "How widespread are AI engineering skills among workers?", "stanford_ai_index", "AI Index 2026 (fig. 7.4.3): AI skills diffusion index (ai engineering skills)"),
# Talent and education
("talent_education", "What share of tertiary graduates study ICT?", "uis_education_ict", "Percentage of graduates from tertiary education graduating from Information and Communication Technologies programmes, both sexes (%)"),
("talent_education", "What share of adults can write a computer program?", "itu_sdg441_skills", "Proportion of individuals with ICT skills (SDG 4.4.1): Writing a computer program using a specialized programming language, all ages, both sexes"),
("talent_education", "What share of employment is in ICT specialist jobs?", "eurostat_ict_specialists", "Employed information and communications technology (ICT) specialists [Percentage of total employment]"),
# Public opinion
("public_opinion", "Do people expect AI to help or harm people?", "lrf_world_risk_poll", "World Risk Poll: AI will help or harm people in the next 20 years, mostly *"),
("public_opinion", "Do people think AI products have more benefits than drawbacks?", "ipsos_ai_monitor", "Ipsos AI Monitor: How much do you agree or disagree with the following? Products and services using artificial intelligence have more benefits than dr*"),
("public_opinion", "Do AI products make people nervous?", "ipsos_ai_monitor", "Ipsos AI Monitor: How much do you agree or disagree with the following? Products and services using artificial intelligence make me nervous*"),
("public_opinion", "How willing are people to trust AI systems?", "kpmg_melbourne_trust_ai", "Melbourne/KPMG Trust in AI 2025: willing to trust AI systems ('somewhat', 'mostly' or 'completely' willing) (% of respondents)"),
("public_opinion", "Do people think AI regulation is needed?", "kpmg_melbourne_trust_ai", "Melbourne/KPMG Trust in AI 2025: regulation of AI is needed (% agreeing: 'somewhat agree', 'agree' or 'strongly agree')"),
# Inclusion
("inclusion", "How large is the gender gap in internet use?", "digital_gender_gaps", "Digital Gender Gaps: internet use in the past 12 months, female-to-male ratio, annual mean of model estimates"),
("inclusion", "How large is the gender gap in mobile phone ownership?", "digital_gender_gaps", "Digital Gender Gaps: mobile phone ownership, female-to-male ratio, annual mean of model estimates"),
# Digital foundations
("digital_foundations", "How developed is each country's ICT infrastructure and use?", "itu_idi", "ITU ICT Development Index, 2026 edition: ICT Development Index (IDI), score"),
("digital_foundations", "How many fixed broadband subscriptions are there per 100 people?", "wdi_broadband", "Fixed broadband subscriptions (per 100 people)"),
("digital_foundations", "How fast is each country's internet?", "mlab_monthly_stats", "M-Lab NDT median download speed"),
("digital_foundations", "How many internet exchange points does each country have?", "pch_ixp_directory", "PCH IXP directory: active Internet exchange points"),
# Trade
("trade", "How important are ICT services in each country's exports?", "wdi_ict_trade", "ICT service exports (% of service exports, BoP)"),
("trade", "How important are ICT goods in each country's exports?", "wdi_ict_trade", "ICT goods exports (% of total goods exports)"),
("trade", "How restrictive is each country towards trade in digital services?", "oecd_digital_stri", "Services trade restrictiveness index (Digital services)"),
# Data governance
("data_governance", "Which countries have data protection laws?", "unctad_dp_legislation", "Global Cyberlaw Tracker: Privacy and Data Protection legislation status"),
("data_governance", "Which countries does the EU recognise as protecting personal data adequately?", "eu_adequacy_decisions", "EU adequacy decision on personal data protection in force (as listed in 2026)"),
("data_governance", "Which countries are members of the Global Cross-Border Privacy Rules Forum?", "global_cbpr_forum", "Global CBPR Forum: member"),
("data_governance", "Which African countries have ratified the Malabo Convention?", "au_malabo_convention", "AU Malabo Convention (cyber security and personal data protection): ratification or accession"),
("data_governance", "How open, useful and reusable is government data?", "oecd_gaag_2025_digital_indexes", "OURdata: open, useful, reusable government data (2025, Digital government and open government data)"),
# Policy and regulation
("policy_regulation", "Which countries have a national AI strategy?", "stanford_ai_index", "AI Index 2026 (fig. 8.2.1): national AI strategy status code"),
("policy_regulation", "How far has each country implemented AI regulation?", "airegulationmap", "AI Regulation Map: implementation index (mean of regulation status, policy lever and enforcement level)"),
("policy_regulation", "How many AI policy initiatives has each government reported?", "stip_compass", "STIP Compass: policy initiatives tagged 'artificial intelligence'"),
("policy_regulation", "How well do national AI policies reflect democratic values?", "caidp_aidv", "CAIDP AI and Democratic Values Index: total score (0 to 12)"),
("policy_regulation", "How many AI-related bills have become law?", "stanford_ai_index", "AI Index 2026 (fig. 8.4.3): AI-related bills passed into law, 2016-25 (sum)"),
# Public sector AI
("public_sector_ai", "How developed is each country's e-government?", "un_egdi", "E-Government Development Index (EGDI)"),
("public_sector_ai", "How mature is each government's use of digital technology?", "worldbank_gtmi", "WB GovTech: Overall Maturity Index (GTMI)"),
("public_sector_ai", "How many public-sector AI use cases are recorded in European countries?", "jrc_pstw", "JRC Public Sector Tech Watch: public-sector AI use cases recorded, all statuses (in file)"),
("public_sector_ai", "Which governments use AI for public surveillance?", "carnegie_aigs", "AI Global Surveillance Index: documented AI and big data public surveillance capabilities"),
# Responsible AI
("responsible_ai", "How many AI incidents and controversies are recorded in each country?", "aiaaic", "AIAAIC Repository: AI, algorithmic and automation incidents and controversies recorded with the country as jurisdiction, by year of occurren*"),
("responsible_ai", "How well do countries protect against AI bias and discrimination?", "stanford_ai_index", "AI Index 2026 (fig. 3.7.1): Global Index on Responsible AI assessment: bias and unfair discrimination"),
("responsible_ai", "How well do countries protect data and privacy in AI?", "stanford_ai_index", "AI Index 2026 (fig. 3.6.1): Global Index on Responsible AI assessment: data protection and privacy"),
# Military AI
("military_ai", "Which countries support a treaty on autonomous weapons?", "adr_state_positions", "ADR state position: supports the negotiation of a legally binding instrument on autonomous weapons systems*"),
("military_ai", "How did countries vote on the 2025 UN resolution on lethal autonomous weapons?", "undl_unga_votes", "UN General Assembly recorded vote, A/RES/80/57 (Lethal autonomous weapons systems)"),
("military_ai", "How did countries vote on the UN resolution on AI in the military domain?", "undl_unga_votes", "UN General Assembly recorded vote, A/RES/79/239*"),
("military_ai", "Which countries endorsed the REAIM 2026 declaration on military AI?", "reaim2026_pathways", "REAIM 2026 Pathways to Action (A Coruna Declaration): endorsing country"),
# International cooperation
("international_cooperation", "Which countries adhere to the OECD AI Principles?", "oecd_ai_recommendation_adherents", "OECD AI Principles: adheres to the OECD Recommendation on Artificial Intelligence (OECD/LEGAL/0449)"),
("international_cooperation", "Which countries endorsed the Bletchley Declaration?", "bletchley_declaration", "Bletchley Declaration (AI Safety Summit 2023): country represented and endorsing"),
("international_cooperation", "Which countries signed the Paris AI Action Summit statement?", "paris_ai_action_statement", "AI Action Summit 2025: Statement on Inclusive and Sustainable AI for People and the Planet, signatory"),
("international_cooperation", "Which countries belong to the Hiroshima AI Process Friends Group?", "haip_friends_group", "Hiroshima AI Process Friends Group: member"),
("international_cooperation", "Which countries belong to the international network of AI safety institutes?", "naaimes", "International Network for Advanced AI Measurement*"),
("international_cooperation", "How did countries vote on the UN International Day of Safe, Secure and Trustworthy AI?", "undl_unga_votes", "UN General Assembly recorded vote, A/RES/80/302*"),
# Composite indices
("composite_indices", "How prepared is each country for AI?", "imf_aipi", "IMF AI Preparedness Index: overall index"),
("composite_indices", "How innovative is each country's economy?", "wipo_gii", "Global Innovation Index 2026: Global Innovation Index, score"),
("composite_indices", "How advanced is AI in Latin American countries?", "ilia", "ILIA 2026: ILIA total score (0 to 100)"),
("composite_indices", "How developed is the digital economy in Arab countries?", "arab_digital_economy_index", "Arab Digital Economy Index 2026: overall score (0 to 100)"),
]


def main(dictfile):
    d = pd.read_csv(dictfile)
    rows = []
    for dom, q, sid, name in S:
        sub = d[d.Source_ID == sid]
        if "*" in name:
            pre, _, post = name.partition("*")
            hit = sub[sub.Indicator.str.startswith(pre) & sub.Indicator.str.contains(post, regex=False)]
        else:
            hit = sub[sub.Indicator == name]
        rows.append(dict(domain=dom, question=q, Source_ID=sid, metric=name, n_metrics=len(hit),
                         countries=int(hit.Countries.max()) if len(hit) else 0,
                         first_year=int(hit.First_Year.min()) if len(hit) else None,
                         last_year=int(hit.Last_Year.max()) if len(hit) else None))
    r = pd.DataFrame(rows)
    return r


if __name__ == "__main__":
    r = main(sys.argv[1])
    r.to_csv(sys.argv[2], index=False)
    bad = r[r.n_metrics == 0]
    print("indicators", len(r), "| domains", r.domain.nunique(), "| metrics covered", r.n_metrics.sum(), "| unmatched", len(bad))
    if len(bad):
        print(bad[["Source_ID", "metric"]].to_string())
    print(r.groupby("domain").size().sort_values(ascending=False).to_string())
