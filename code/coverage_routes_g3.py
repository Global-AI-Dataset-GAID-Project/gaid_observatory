"""COVERAGE ROUTES FOR GATE G3 ONLY. The tier assignment in this script is the first version of the
selection rule, rejected by Jason Hung on 2026-12-21 because it admitted 99.1 percent of metrics.
Use only the AI activity weight and the routes A, B, C, E and F computed here. In Step 1 of
methodology/METHODOLOGY_indicator_selection.md, route A is the test "Many countries", route B is
"High AI activity", route C is "Official data", route E is "List of countries" and route F is
"One region"."""
"""GAID Observatory inclusion rule (GOIR), version 1.

Assigns every metric of a GAID wave to one presentation tier:
  explorer            metric of a qualifying template (shown in an explorer)
  chart page          metric of a qualifying chart unit (own chart page)
  supporting series   auxiliary series attached to a qualifying chart (band, tooltip, table)
  profile and catalogue  shown on country profiles and in the data catalogue only

Usage: python3 -I goir_v1.py <path to GAID_w{n}_v{m}_dataset folder> <World Bank class csv> <output folder>
The World Bank class csv has columns ISO3, region, income (from api.worldbank.org/v2/country).
"""
import re
import sys
from pathlib import Path

import pandas as pd

CFG = {
    "A_min_countries": 50,          # Route A, breadth
    "A_min_regions": 4,             # of the 7 World Bank regions
    "B_anchor_top_k": 2,            # Route B threshold = combined weight of the top k countries
    "B_min_countries": 2,
    "C_min_countries": 20,          # Route C, official panel
    "C_kinds": ("Official statistics", "Survey, probability sample"),
    "C_igo_composites": {           # composite indices published by intergovernmental bodies
        "imf_aipi", "itu_gci", "itu_idi", "oecd_dgi_2025", "oecd_digital_stri",
        "oecd_gaag_2025_digital_indexes", "oecd_indigo", "oecd_ndsc", "oecd_ogd_2025",
        "oecd_stri_sectors", "un_egdi", "wipo_gii", "worldbank_gtmi", "ilia"},
    "D_floor": 10,                  # Route D, domain floor (chart units per domain)
    "D_min_countries": 2,
    "E_kind": "Signatory, membership, vote or legal status list",   # Route E, status lists
    "F_min_countries": 20,          # Route F, regional panel
    "F_min_region_share": 0.5,
    "weight_series": [              # AI activity weight: mean of the two country shares;
        # years are complete calendar years only (set again for each wave)
        ("OpenAlex: works with primary topic in subfield 1702 Artificial Intelligence (full counting)", range(2021, 2026)),
        ("Developers who pushed code, quarterly average", [2025]),
    ],
}

AUX = re.compile(r"(?-i:\(n\)|\(n,|\bn\))|(?i:weighted base|days with data|percentile of the posterior|"
                 r"\((?:high|low)\)|standard error|confidence interval|, rank$|\brank of\b)")


def stem(metric):
    """Chart-unit key: drop a survey answer option and high/low bound markers."""
    metric = re.sub(r"[:,]\s*'[^']*'\s*\([^)]*\)\s*$", "", metric)
    return re.sub(r"\s*\((?:high|low)\)", "", metric)


def main(ds, wbfile, out):
    ds, out = Path(ds), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    m = pd.read_parquet(ds / "gaid_w2_v1_master.parquet",
                        columns=["Year", "ISO3", "Metric", "Value", "Source_ID", "Domain"])
    dic = pd.read_csv(ds / "metadata" / "gaid_w2_v1_metric_dictionary.csv")
    src = pd.read_csv(ds / "gaid_w2_v1_sources.csv").set_index("Source_ID")
    wb = pd.read_csv(wbfile).set_index("ISO3")

    # AI activity weight
    shares = []
    for metric, years in CFG["weight_series"]:
        x = m[(m.Metric == metric) & (m.Year.isin(list(years)))].groupby("ISO3").Value.sum()
        shares.append(x / x.sum())
    w = pd.concat(shares, axis=1).fillna(0).mean(axis=1).sort_values(ascending=False)
    w.rename("weight").to_csv(out / "ai_activity_weight.csv")
    b_thr = w.head(CFG["B_anchor_top_k"]).sum()

    # per-metric coverage
    cov = m[["Source_ID", "Metric", "ISO3"]].drop_duplicates()
    cov["w"] = cov.ISO3.map(w).fillna(0)
    cov["reg"] = cov.ISO3.map(wb.region)
    st = cov.groupby(["Source_ID", "Metric"]).agg(
        nc=("ISO3", "nunique"), wcov=("w", "sum"), nreg=("reg", "nunique"),
        topreg=("reg", lambda r: r.value_counts().iloc[0] if r.notna().any() else 0)).reset_index()
    st["topshare"] = st.topreg / st.nc
    st = st.merge(m.groupby(["Source_ID", "Metric"]).Domain.first().rename("dom").reset_index(),
                  on=["Source_ID", "Metric"])
    st = st.merge(dic[["Source_ID", "Indicator", "Template"]].rename(columns={"Indicator": "Metric"}),
                  on=["Source_ID", "Metric"], how="left")
    st["kind"] = st.Source_ID.map(src.Source_Kind)
    st["aux"] = st.Metric.str.contains(AUX)

    def routes(df):
        a = (df.nc >= CFG["A_min_countries"]) & (df.nreg >= CFG["A_min_regions"])
        b = (df.wcov >= b_thr - 1e-9) & (df.nc >= CFG["B_min_countries"])
        c = ((df.kind.isin(CFG["C_kinds"]) | ((df.kind == "Composite index") & df.Source_ID.isin(CFG["C_igo_composites"])))
             & (df.nc >= CFG["C_min_countries"]))
        e = df.kind == CFG["E_kind"]
        f = (df.nc >= CFG["F_min_countries"]) & (df.topshare >= CFG["F_min_region_share"])
        return pd.DataFrame({"A": a, "B": b, "C": c, "E": e, "F": f})

    # templates -> explorers (coverage of the template as a whole)
    t = st[st.Template.notna()]
    tc = cov.merge(t[["Source_ID", "Metric", "Template"]], on=["Source_ID", "Metric"])
    tt = tc.groupby(["Source_ID", "Template"]).agg(
        nc=("ISO3", "nunique"), wcov=("w", lambda s: 0), nreg=("reg", "nunique"),
        topreg=("reg", lambda r: r.value_counts().iloc[0] if r.notna().any() else 0)).reset_index()
    tt["wcov"] = tc.drop_duplicates(["Source_ID", "Template", "ISO3"]).groupby(["Source_ID", "Template"]).w.sum().values
    tt["topshare"] = tt.topreg / tt.nc
    tt["kind"] = tt.Source_ID.map(src.Source_Kind)
    tt = pd.concat([tt, routes(tt)], axis=1)
    tt["route"] = tt[list("ABCEF")].idxmax(axis=1).where(tt[list("ABCEF")].any(axis=1), "")
    tt.to_csv(out / "explorer_templates.csv", index=False)
    t = t.merge(tt[["Source_ID", "Template", "route"]], on=["Source_ID", "Template"])

    # stand-alone metrics -> chart units
    s = st[st.Template.isna()].copy()
    s["unit"] = s.Metric.map(stem)
    core = s[~s.aux].copy()
    core = pd.concat([core, routes(core)], axis=1)
    u = core.groupby(["Source_ID", "unit"]).agg(
        dom=("dom", "first"), nc=("nc", "max"), wcov=("wcov", "max"), n_metrics=("Metric", "size"),
        **{k: (k, "max") for k in "ABCEF"}).reset_index()
    u["route"] = u[list("ABCEF")].idxmax(axis=1).where(u[list("ABCEF")].any(axis=1), "")
    for _, g in u.groupby("dom"):
        k = (g.route != "").sum()
        if k < CFG["D_floor"]:
            add = g[(g.route == "") & (g.nc >= CFG["D_min_countries"])].nlargest(CFG["D_floor"] - k, "wcov").index
            u.loc[add, "route"] = "D"
    u.to_csv(out / "chart_units.csv", index=False)
    core = core.drop(columns=list("ABCEF")).merge(u[["Source_ID", "unit", "route"]], on=["Source_ID", "unit"])
    ok_units = set(zip(u[u.route != ""].Source_ID, u[u.route != ""].unit))
    ax = s[s.aux].copy()
    ax["route"] = ["parent" if k in ok_units else "" for k in zip(ax.Source_ID, ax.unit)]

    tiers = pd.concat([
        t.assign(tier=t.route.map(lambda r: "explorer" if r else "profile and catalogue")),
        core.assign(tier=core.route.map(lambda r: "chart page" if r else "profile and catalogue")),
        ax.assign(tier=ax.route.map(lambda r: "supporting series" if r else "profile and catalogue")),
    ])[["Source_ID", "Metric", "dom", "nc", "wcov", "nreg", "kind", "Template", "route", "tier"]]
    tiers.to_csv(out / "metric_tiers.csv", index=False)

    vis = tiers.tier != "profile and catalogue"
    lines = [f"Route B threshold (top {CFG['B_anchor_top_k']}: {', '.join(w.head(2).index)}): {b_thr:.4f}",
             f"Metrics: {len(tiers)}; visualised: {vis.sum()} ({vis.mean():.1%})",
             f"Tiers: {tiers.tier.value_counts().to_dict()}",
             f"Chart pages: {(u.route != '').sum()}; by route: {u[u.route != ''].route.value_counts().to_dict()}",
             f"Explorers (template sources): {tt[tt.route != ''].Source_ID.nunique()} of {tt.Source_ID.nunique()}",
             f"Sources visualised: {tiers[vis].Source_ID.nunique()} of {tiers.Source_ID.nunique()}",
             f"Sources not visualised: {sorted(set(tiers.Source_ID) - set(tiers[vis].Source_ID))}",
             f"Domains visualised: {tiers[vis].dom.nunique()} of {tiers.dom.nunique()}"]
    by = tiers.groupby("dom").agg(metrics=("tier", "size"), visualised=("tier", lambda x: (x != "profile and catalogue").sum()))
    by = by.join(u[u.route != ""].groupby("dom").size().rename("chart_pages")).fillna(0).astype(int)
    by["share_pct"] = (by.visualised / by.metrics * 100).round(1)
    by.sort_values("visualised", ascending=False).to_csv(out / "summary_by_domain.csv")
    (out / "summary.txt").write_text("\n".join(lines) + "\n\n" + by.sort_values("visualised", ascending=False).to_string() + "\n")
    print((out / "summary.txt").read_text())


if __name__ == "__main__":
    main(*sys.argv[1:4])
