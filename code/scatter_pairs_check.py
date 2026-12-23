# Checks rule S3 (design/CHART_SPECIFICATION.md, Section 7) for every pair in
# registry/scatter_pairs_w2v1.csv: countries with values on both indicators,
# with the two years at most 2 years apart; picks the pair of years with most countries
# (ties go to the later year). Input: GAID w2 v1 master file as a pickle with columns
# Year, ISO3, Metric, Value, Source_ID, Domain. Run: python3 -P code/scatter_pairs_check.py <master.pkl>
import sys, pandas as pd
m = pd.read_pickle(sys.argv[1])
reg = pd.read_csv('registry/indicators_w2v1.csv').set_index('indicator_id')
head = pd.read_csv('registry/inputs/headline_metric_numeric.csv').set_index('id')
pairs = pd.read_csv('registry/scatter_pairs_w2v1.csv')
def series(i):
    d = m[(m.Source_ID == reg.loc[i, 'Source_ID']) & (m.Metric == head.loc[i, 'metric'])]
    return d.dropna(subset=['Value']).groupby(['ISO3', 'Year']).Value.first().unstack()
for _, p in pairs.iterrows():
    A, B = series(p.x_indicator), series(p.y_indicator); best = (0, 0, None, None)
    for ya in A.columns:
        for yb in B.columns:
            if abs(ya - yb) <= 2:
                n = len(A[ya].dropna().index.intersection(B[yb].dropna().index))
                if (n, min(ya, yb)) > best[:2]: best = (n, min(ya, yb), ya, yb)
    print(p.pair_id, p.x_indicator, best[2], p.y_indicator, best[3], 'countries:', best[0], 'S3 pass' if best[0] >= 20 else 'S3 FAIL')
