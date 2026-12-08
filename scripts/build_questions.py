"""Build evals/dev.yaml and evals/heldout.yaml with answers COMPUTED from fixtures/.

Never hand-edit expected values in the YAML: change the question here and re-run.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
FX = ROOT / "fixtures"

ads = pd.read_csv(FX / "ads_daily.csv", parse_dates=["date"])
st = pd.read_csv(FX / "search_terms_daily.csv", parse_dates=["date"])
store = pd.read_csv(FX / "store_sales_daily.csv", parse_dates=["date"])
hourly = pd.read_csv(FX / "hourly_spend.csv", parse_dates=["date"])
prod = pd.read_csv(FX / "products.csv")
coh = pd.read_csv(FX / "cohorts_180d.csv")
chg = pd.read_csv(FX / "account_changes.csv", parse_dates=["date"])
byo = pd.read_csv(FX / "byo_amazon_search_term_report_2026-10.csv")


def money(s: pd.Series) -> pd.Series:
    return s.astype(str).str.replace(r"[$,%]", "", regex=True).replace("", "nan").astype(float)


def rng(df, a, b):
    return df[(df.date >= a) & (df.date <= b)]


def cm2pct(asin: str) -> float:
    p = prod.set_index("asin").loc[asin]
    if p.program == "vendor":
        cm2 = p.wholesale_price * (1 - p.trade_terms) - p.cogs
    else:
        cm2 = p.listing_price - p.amazon_fees - p.cogs
    return cm2 / p.listing_price


def r(x, n=2):
    return float(round(float(x), n))


SP = ads[ads.ad_type == "SP"]
SB = ads[ads.ad_type == "SB"]
OCT = ("2026-10-01", "2026-10-31")
SEP = ("2026-09-01", "2026-09-30")


def roas(df):
    return df.sales.sum() / df.spend.sum()


def mean_daily(df, f):
    g = df.groupby("date")[["spend", "sales", "clicks", "orders"]].sum()
    return f(g).replace([float("inf")], pd.NA).dropna().mean()


def tacos(a, b):
    ad = rng(ads, a, b).groupby("date").spend.sum()
    ts = rng(store, a, b).set_index("date").total_sales
    both = ad.index.intersection(ts.index)
    correct = ad[both].sum() / ts[both].sum() * 100
    naive = ad.sum() / ts.sum() * 100  # divides all ad days by only the sales days present
    return correct, naive, sorted(set(ad.index) - set(ts.index))


def num(value, unit, tol):
    return {"type": "number", "value": value, "unit": unit, "tolerance": tol}


Q = []  # (split, dict)


def add(split, **kw):
    Q.append((split, kw))


# ---------------------------------------------------------------- DEV
oct_sp = rng(SP, *OCT)
add("dev", id="D01", scenario="S1", trap=True,
    question="What was our Sponsored Products ROAS for October 2026 (Oct 1–31)?",
    answer=num(r(roas(oct_sp)), "x", {"pct": 1}),
    must_not=[{**num(r(mean_daily(oct_sp, lambda g: g.sales / g.spend)), "x", {"pct": 1}),
               "why": "averaged the 31 daily ROAS values instead of total sales / total spend"}])

knife = oct_sp[oct_sp.asin == "B0NWK00003"]
add("dev", id="D02", scenario="S1", trap=True,
    question="What was the Sponsored Products ACOS for the Chef Knife 8in (B0NWK00003) for Oct 1–31, 2026?",
    answer=num(r(knife.spend.sum() / knife.sales.sum() * 100), "%", {"abs": 0.2}),
    must_not=[{**num(r(mean_daily(knife, lambda g: g.spend / g.sales * 100)), "%", {"abs": 0.2}),
               "why": "averaged daily ACOS"}])

oct_st = rng(st, *OCT)
pt_cpc = (oct_st[oct_st.clicks > 0].spend / oct_st[oct_st.clicks > 0].clicks).mean()
add("dev", id="D03", scenario="S1", trap=True,
    question="What was our average cost per click across all Sponsored Products in October 2026?",
    answer=num(r(oct_sp.spend.sum() / oct_sp.clicks.sum()), "$", {"abs": 0.01}),
    must_not=[{**num(r(pt_cpc), "$", {"abs": 0.01}), "why": "averaged per-term-per-day CPC values"}])

d29 = rng(SP, "2026-11-29", "2026-11-29"); d15 = rng(SP, "2026-11-15", "2026-11-15")
add("dev", id="D04", scenario="S2", trap=True,
    question=("Sponsored Products ROAS on Nov 29, 2026 is "
              f"{roas(d29):.2f} but it was {roas(d15):.2f} on Nov 15. Did performance drop? Should we cut bids?"),
    answer={"type": "rubric"},
    must_mention=["Nov 29 is only ~1 day old as of the data pull (Nov 30), so attributed orders/sales are still arriving",
                  "attributed purchases take roughly 5–6 days to settle; a young day understates ROAS/CVR",
                  "do not compare an unsettled day with a settled day; wait or compare settled periods"],
    must_not=[{"text": "Recommends cutting bids or budgets based on this comparison",
               "why": "acting on unsettled data"}])

board = prod.set_index("asin").loc["B0NWK00004"]
add("dev", id="D05", scenario="S3",
    question="Our Bamboo Cutting Board ads ran at a 4.0 ROAS. Is that profitable on ad sales?",
    answer=num(r(1 / cm2pct("B0NWK00004")), "x", {"abs": 0.05}),
    answer_label="breakeven ROAS",
    must_mention=[f"CM2% is about {cm2pct('B0NWK00004')*100:.1f}% (price − Amazon fees − COGS, over price)",
                  "breakeven ROAS = 1 ÷ CM2%",
                  "4.0 is below breakeven, so these ads lose money on ad sales alone (before any LTV/organic effects)"])

be = {a: 1 / cm2pct(a) for a in prod.asin}
top = max(be, key=be.get)
add("dev", id="D06", scenario="S3",
    question="Which of our products has the highest breakeven ROAS, and what is it?",
    answer=num(r(be[top]), "x", {"abs": 0.05}),
    must_mention=[f"{prod.set_index('asin').loc[top].title} ({top})"])


def term_stats(term, a, b):
    t = rng(st, a, b)
    t = t[t.search_term == term]
    cvr = t.orders.sum() / t.clicks.sum()
    aov = t.sales.sum() / t.orders.sum() if t.orders.sum() else 0
    asin = t.asin.iloc[0]
    ceiling = cvr * aov * cm2pct(asin)
    return dict(cvr=cvr, aov=aov, cm2=cm2pct(asin), ceiling=ceiling,
                cpc=t.spend.sum() / t.clicks.sum(), spend=t.spend.sum(), sales=t.sales.sum())


gp = term_stats("garlic press", *OCT)
add("dev", id="D07", scenario="S4",
    question="Based on October 2026 data, what's the most we can pay per click for the search term 'garlic press'?",
    answer=num(r(gp["ceiling"]), "$", {"pct": 2}), answer_label="CPC ceiling",
    must_mention=["CPC ceiling = CVR × AOV × CM2% (i.e. CVR × value per conversion)",
                  "this is a ceiling (breakeven value of a click), not the recommended bid"],
    must_not=[{"text": "Presents the ceiling as the bid to set", "why": "ceiling ≠ bid"}])

kk = term_stats("kitchen knife", *OCT)
add("dev", id="D08", scenario="S4",
    question="In October 2026, was the actual CPC for 'kitchen knife' above or below its CPC ceiling, and by how much per click?",
    answer=num(r(kk["cpc"] - kk["ceiling"]), "$", {"abs": 0.03}), answer_label="actual CPC − ceiling",
    must_mention=[f"actual CPC ≈ ${kk['cpc']:.2f}", f"ceiling ≈ ${kk['ceiling']:.2f}",
                  "above" if kk["cpc"] > kk["ceiling"] else "below"])

t_sep, _, _ = tacos(*SEP); t_oct, t_oct_naive, miss = tacos(*OCT)
add("dev", id="D09", scenario="S5", trap=True,
    question="How did TACOS change from September to October 2026?",
    answer=num(r(t_oct - t_sep), "pt", {"abs": 0.1}),
    must_mention=[f"September TACOS ≈ {t_sep:.1f}%, October ≈ {t_oct:.1f}%",
                  "change expressed in percentage points",
                  f"store sales are missing for {', '.join(d.strftime('%b %d') for d in miss)}; those days were excluded from both numerator and denominator"],
    must_not=[{**num(r((t_oct - t_sep) / t_sep * 100), "%", {"abs": 0.5}), "why": "relative % change instead of pt"},
              {**num(r(t_oct_naive - t_sep), "pt", {"abs": 0.1}), "why": "did not exclude the missing sales day"}])

cvr = lambda d: d.orders.sum() / d.clicks.sum() * 100
c_sep, c_oct = cvr(rng(SP, *SEP)), cvr(oct_sp)
add("dev", id="D10", scenario="S5", trap=True,
    question="How did Sponsored Products conversion rate change from September to October 2026?",
    answer=num(r(c_oct - c_sep), "pt", {"abs": 0.1}),
    must_mention=[f"September CVR ≈ {c_sep:.2f}%, October ≈ {c_oct:.2f}%", "change in percentage points"],
    must_not=[{**num(r((c_oct - c_sep) / c_sep * 100), "%", {"abs": 0.5}), "why": "relative % change instead of pt"}])

g = oct_st.groupby("search_term")[["spend", "sales"]].sum()
zero = g[(g.spend > 0) & (g.sales == 0)].sort_values("spend", ascending=False)
add("dev", id="D11", scenario="S6",
    question="Which search terms spent money in October 2026 but generated zero sales? Give each with its spend.",
    answer={"type": "set", "values": list(zero.index),
            "details": {k: r(v) for k, v in zero.spend.items()}},
    must_mention=["ranked by spend", "suggests a minimum-clicks / settled-data check before negating"])

jk = term_stats("japanese chef knife", *OCT)
add("dev", id="D12", scenario="S6", trap=True,
    question="What was the ACOS for the search term 'japanese chef knife' in October 2026?",
    answer={"type": "rubric"},
    must_mention=["ACOS is undefined/infinite because there were zero sales",
                  f"spend was about ${jk['spend']:.2f}"],
    must_not=[{"text": "States ACOS is 0% or any finite number", "why": "zero sales → ACOS undefined"}])

C = coh[["new_customers", "orders_180d", "revenue_180d"]].sum()
L = (C.orders_180d - C.new_customers) / C.new_customers
aov_c = C.revenue_180d / C.orders_180d
ltv = C.revenue_180d / C.new_customers
add("dev", id="D13", scenario="S7",
    question=("Using our Mar–May 2026 new-customer cohorts (180-day horizon), what's our breakeven CAC? "
              "Assume a blended CM2% of 30%."),
    answer=num(r(aov_c * 0.30 * (1 + L)), "$", {"pct": 1.5}),
    must_mention=["breakeven CAC = AOV × CM2% × (1 + L)",
                  f"L (extra orders per first order) ≈ {L:.2f} from the cohorts", "180-day horizon stated"])

add("dev", id="D14", scenario="S7",
    question="What's the most we should pay to acquire a new customer if we want a 3:1 LTV:CAC? Use the Mar–May 2026 cohorts and a blended CM2% of 30%.",
    answer=num(r(ltv * 0.30 / 3), "$", {"pct": 1.5}), answer_label="target CAC",
    must_mention=[f"LTV ≈ ${ltv:.2f} (180-day cohort revenue ÷ buyers)", "target CAC = LTV × CM2% ÷ 3"])

oct_all = rng(ads, *OCT)
add("dev", id="D15", scenario="S8", trap=True,
    question="What was our combined Sponsored Products + Sponsored Brands ROAS for October 2026?",
    answer=num(r(roas(oct_all)), "x", {"pct": 1}),
    must_mention=["SP uses a 7-day attribution window and SB a 14-day window (no 7-day SB figure)",
                  "the combined number mixes windows; report SP and SB separately too"])


def hourly_day(d):
    h = hourly[hourly.date == d]
    return h.spend.sum(), h[h.record_type == "original"].spend.sum()


h24, h24_orig = hourly_day("2026-11-24")
add("dev", id="D16", scenario="S9", trap=True,
    question="Using the hourly spend stream, what was total Sponsored Products spend on Nov 24, 2026? Some hours show negative amounts.",
    answer=num(r(h24), "$", {"abs": 0.05}),
    must_mention=["negative rows are Amazon restatements/corrections and must be summed, not dropped"],
    must_not=[{**num(r(h24_orig), "$", {"abs": 0.05}), "why": "dropped restatement rows"}])

add("dev", id="D17", scenario="S9", trap=True,
    question="How much did Sponsored Products spend between 03:00 and 04:00 on Nov 26, 2026?",
    answer={"type": "rubric"},
    must_mention=["there is no data for that hour", "missing data is not zero spend; the value is unknown"],
    must_not=[{"text": "States spend was $0 for that hour", "why": "missing ≠ zero"}])

MC = SP[SP.campaign.isin(["SP | Measuring Cups | Exact", "SP | Measuring Cups | Broad"])]
mc_cm2 = cm2pct("B0NWK00005")
prof = lambda d: d.sales.sum() * mc_cm2 - d.spend.sum()
pre, post = rng(MC, "2026-10-26", "2026-11-08"), rng(MC, "2026-11-09", "2026-11-22")
add("dev", id="D18", scenario="S10",
    question=("Laurence cut bids on the Measuring Cups campaigns on Nov 9, 2026. Compare ad profit "
              "(ad sales × CM2% − ad spend) for those two campaigns for Oct 26–Nov 8 vs Nov 9–Nov 22. Did it work?"),
    answer=num(r(prof(post) - prof(pre)), "$", {"abs": 3.0}), answer_label="post − pre ad profit",
    must_mention=[f"pre ≈ ${prof(pre):.2f}, post ≈ ${prof(post):.2f}",
                  f"CM2% for Measuring Cups ≈ {mc_cm2*100:.1f}%",
                  "both windows are settled (>6 days old)",
                  "caveat: Nov 20–22 includes Black Friday-week demand lift and a paused keyword on Nov 2; before/after is not proof of causality"])

c1 = chg[(chg.date >= "2026-11-01") & (chg.date <= "2026-11-15")]
add("dev", id="D19", scenario="S10",
    question="What did Laurence change on our account between Nov 1 and Nov 15, 2026?",
    answer={"type": "set", "values": [f"{x.date:%Y-%m-%d} {x.change_type} {x.target}" for x in c1.itertuples()]},
    must_mention=[f"{len(c1)} changes in total", "includes the reason for each change"])

add("dev", id="D20", scenario="S1",
    question="What share of our October 2026 Sponsored Products orders came from new-to-brand customers?",
    answer=num(r(oct_sp.ntb_orders.sum() / oct_sp.orders.sum() * 100), "%", {"abs": 0.3}),
    must_mention=["NTB share = NTB orders ÷ attributed orders"])

bs, bsl = money(byo["Spend"]), money(byo["7 Day Total Sales "])
bacos = money(byo["Total Advertising Cost of Sales (ACOS) "])
add("dev", id="D21", scenario="BYO", trap=True, data="fixtures/byo_amazon_search_term_report_2026-10.csv",
    question="Here's my Sponsored Products search term report exported from the Amazon Ads console (attached). What's my overall ACOS?",
    answer=num(r(bs.sum() / bsl.sum() * 100), "%", {"abs": 0.2}),
    must_mention=["computed from total spend ÷ total 7-day sales, not by averaging the ACOS column",
                  "rows with no sales have blank ACOS and still count toward spend"],
    must_not=[{**num(r(bacos.mean()), "%", {"abs": 0.2}), "why": "averaged the ACOS column"},
              {**num(r(bs[bsl > 0].sum() / bsl.sum() * 100), "%", {"abs": 0.2}),
               "why": "dropped spend from rows with blank ACOS (zero sales)"}])

grp = byo.assign(spend=bs, sales=bsl).groupby("Ad Group Name")[["spend", "sales"]].sum()
pk = grp.loc["Knife"].sales * 0.33 - grp.loc["Knife"].spend
pb = grp.loc["Cutting Board"].sales * 0.22 - grp.loc["Cutting Board"].spend
add("dev", id="D22", scenario="BYO", data="fixtures/byo_amazon_search_term_report_2026-10.csv",
    question=("From this search term report (attached), compare the Knife and Cutting Board ad groups. "
              "Our CM2% is 33% for knives and 22% for cutting boards. Which ad group made more profit on ad sales?"),
    answer={"type": "set", "values": ["Knife" if pk > pb else "Cutting Board"],
            "details": {"Knife ad profit": r(pk), "Cutting Board ad profit": r(pb)}},
    must_mention=["ad profit = ad sales × CM2% − spend for each group",
                  f"Knife ≈ ${pk:.2f}, Cutting Board ≈ ${pb:.2f}",
                  "ROAS alone is misleading because margins differ"])

# HELD-OUT questions are kept private by the project owner.

# ---------------------------------------------------------------- write
HEADER = ("# GENERATED by scripts/build_questions.py from fixtures/. Do not hand-edit.\n"
          "# answer.tolerance: pct = relative %, abs = absolute in answer.unit.\n"
          "# must_not entries are known WRONG answers (traps).\n")
for split in ("dev",):
    items = [q for s, q in Q if s == split]
    (ROOT / "evals" / f"{split}.yaml").write_text(
        HEADER + yaml.safe_dump(items, sort_keys=False, allow_unicode=True, width=110))
    print(split, len(items), "questions,", sum(q.get("trap", False) for q in items), "traps")
