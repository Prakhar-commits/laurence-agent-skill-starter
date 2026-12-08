"""Deterministic synthetic dataset for the amazon-ads-analyst skill evals.

Fake brand: "Northwind Kitchen". Data window 2026-09-01 .. 2026-11-29, pulled on 2026-11-30.
Everything is seeded; running this twice produces byte-identical files.

Deliberate traps baked into the data:
  * last 6 days are UNSETTLED (attributed orders/sales under-reported, like Amazon)
  * store_sales_daily is missing 2026-10-12 and 2026-11-08 (TACOS rule)
  * 4 search terms have spend but zero sales (infinite ACOS)
  * SP rows use a 7-day attribution window, SB rows use 14-day (mixed windows)
  * hourly stream has negative restatement rows and one missing hour (2026-11-26 03:00)
  * Laurence lowered bids on Measuring Cups terms on 2026-11-09 and paused one keyword on 2026-11-02
  * Oct 6-7 deal event + day-level CPC swings: high-spend days have LOW ROAS, so
    averaging daily ROAS != period ROAS
  * daily ROAS varies a lot, so averaging daily ROAS != period ROAS
"""
from __future__ import annotations

import csv
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np

SEED = 42
START = date(2026, 9, 1)
END = date(2026, 11, 29)  # last full day
AS_OF = date(2026, 11, 30)
OUT = Path(__file__).resolve().parent.parent / "fixtures"

# age (days since date, relative to AS_OF) -> share of final 7-day orders already reported
SETTLE = {1: 0.86, 2: 0.90, 3: 0.94, 4: 0.97, 5: 0.985, 6: 0.995}

PRODUCTS = [
    # asin, title, program, price, fees, cogs, wholesale, trade_terms
    ("B0NWK00001", "Garlic Press Pro", "seller", 24.99, 8.10, 6.00, None, None),
    ("B0NWK00002", "Silicone Spatula Set", "seller", 19.99, 7.20, 5.20, None, None),
    ("B0NWK00003", "Chef Knife 8in", "seller", 49.99, 12.50, 21.00, None, None),
    ("B0NWK00004", "Bamboo Cutting Board", "seller", 34.99, 10.40, 16.90, None, None),
    ("B0NWK00005", "Measuring Cups Set", "seller", 14.99, 6.30, 6.30, None, None),
    ("B0NWK00006", "Cast Iron Skillet 10in", "vendor", 39.99, None, 11.00, 22.00, 0.10),
]

# search term, asin index, campaign, match type, base daily clicks, cvr, cpc
TERMS = [
    ("garlic press", 0, "SP | Garlic Press | Exact", "exact", 38, 0.140, 0.95),
    ("garlic crusher", 0, "SP | Garlic Press | Exact", "exact", 14, 0.110, 0.80),
    ("northwind garlic press", 0, "SP | Brand Defense | Exact", "exact", 6, 0.320, 0.40),
    ("stainless garlic mincer", 0, "SP | Garlic Press | Broad", "broad", 11, 0.075, 0.85),
    ("garlic press dishwasher safe", 0, "SP | Garlic Press | Broad", "broad", 5, 0.0, 0.90),
    ("silicone spatula", 1, "SP | Spatula | Exact", "exact", 30, 0.105, 0.70),
    ("spatula set", 1, "SP | Spatula | Exact", "exact", 22, 0.090, 0.75),
    ("heat resistant spatula", 1, "SP | Spatula | Broad", "broad", 12, 0.080, 0.65),
    ("rubber scraper kitchen", 1, "SP | Spatula | Broad", "broad", 9, 0.0, 0.60),
    ("chef knife", 2, "SP | Knife | Exact", "exact", 42, 0.060, 1.85),
    ("8 inch chef knife", 2, "SP | Knife | Exact", "exact", 20, 0.075, 1.70),
    ("kitchen knife", 2, "SP | Knife | Broad", "broad", 35, 0.038, 1.60),
    ("japanese chef knife", 2, "SP | Knife | Broad", "broad", 16, 0.0, 2.10),
    ("northwind knife", 2, "SP | Brand Defense | Exact", "exact", 5, 0.300, 0.55),
    ("bamboo cutting board", 3, "SP | Cutting Board | Exact", "exact", 28, 0.085, 1.10),
    ("cutting board", 3, "SP | Cutting Board | Broad", "broad", 40, 0.055, 1.25),
    ("large wood cutting board", 3, "SP | Cutting Board | Broad", "broad", 15, 0.050, 1.30),
    ("cutting board with juice groove", 3, "SP | Cutting Board | Broad", "broad", 10, 0.0, 1.15),
    ("measuring cups", 4, "SP | Measuring Cups | Exact", "exact", 36, 0.120, 0.90),
    ("measuring cups and spoons set", 4, "SP | Measuring Cups | Exact", "exact", 24, 0.100, 0.95),
    ("cheap measuring cups", 4, "SP | Measuring Cups | Broad", "broad", 18, 0.060, 0.85),
    ("stainless measuring cups", 4, "SP | Measuring Cups | Broad", "broad", 13, 0.085, 0.88),
    ("cast iron skillet", 5, "SP | Skillet | Exact", "exact", 33, 0.090, 1.40),
    ("10 inch cast iron pan", 5, "SP | Skillet | Exact", "exact", 17, 0.095, 1.30),
    ("pre seasoned skillet", 5, "SP | Skillet | Broad", "broad", 12, 0.070, 1.35),
]

SB_CAMPAIGNS = [
    # campaign, asin index, base clicks, cvr, cpc
    ("SB | Brand Video | Knives", 2, 25, 0.070, 1.50),
    ("SB | Headline | Kitchen Tools", 0, 30, 0.090, 1.05),
]

PAUSED_TERM = "cheap measuring cups"
PAUSED_ON = date(2026, 11, 2)
BID_CUT_ON = date(2026, 11, 9)
BID_CUT_CAMPAIGNS = {"SP | Measuring Cups | Exact", "SP | Measuring Cups | Broad"}
DEAL_DAYS = {date(2026, 10, 6), date(2026, 10, 7)}  # October deal event: 3x clicks, ~1.6x CPC
MISSING_SALES_DAYS = {date(2026, 10, 12), date(2026, 11, 8)}


def daterange(a: date, b: date):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def demand_mult(d: date) -> float:
    m = 1.0 + 0.12 * (d.weekday() >= 5)  # weekends
    if date(2026, 11, 20) <= d <= date(2026, 11, 29):
        m *= 1.35  # Black Friday / Cyber week (BF = 2026-11-27)
    if d == date(2026, 11, 27):
        m *= 1.4
    return m


def settle_factor(d: date) -> float:
    return SETTLE.get((AS_OF - d).days, 1.0)


def main() -> None:
    rng = np.random.default_rng(SEED)
    OUT.mkdir(parents=True, exist_ok=True)

    # ---------- products ----------
    prod_rows = []
    for asin, title, program, price, fees, cogs, wholesale, tt in PRODUCTS:
        if program == "seller":
            cm2 = round(price - fees - cogs, 2)
        else:
            cm2 = round(wholesale * (1 - tt) - cogs, 2)
        prod_rows.append(
            dict(asin=asin, title=title, program=program, listing_price=price,
                 amazon_fees=fees if fees is not None else "", cogs=cogs,
                 wholesale_price=wholesale if wholesale is not None else "",
                 trade_terms=tt if tt is not None else "")
        )
    write_csv("products.csv", prod_rows)

    prices = [p[3] for p in PRODUCTS]

    # ---------- search-term daily (SP) + truth ----------
    st_rows, truth_rows = [], []
    for d in daterange(START, END):
        dm = demand_mult(d)
        # day-level noise makes daily ROAS volatile
        day_cvr_noise = rng.lognormal(0, 0.28)
        # day-level auction pressure: expensive days spend more AND earn lower ROAS
        day_cpc_noise = rng.lognormal(-0.35**2 / 2, 0.35)  # mean 1.0
        deal_event = d in DEAL_DAYS
        if deal_event:
            day_cpc_noise *= 1.6
        for term, ai, camp, match, base_clicks, cvr, cpc in TERMS:
            if term == PAUSED_TERM and d >= PAUSED_ON:
                continue
            click_mult, cpc_mult = 1.0, 1.0
            if camp in BID_CUT_CAMPAIGNS and d >= BID_CUT_ON:
                click_mult, cpc_mult = 0.85, 0.75
            clicks = int(rng.poisson(base_clicks * dm * click_mult * (3.0 if deal_event else 1.0)))
            impressions = int(clicks / max(rng.normal(0.0045, 0.0006), 0.002)) if clicks else int(rng.poisson(300))
            this_cpc = max(cpc * cpc_mult * day_cpc_noise * rng.normal(1.0, 0.08), 0.15)
            spend = round(clicks * this_cpc, 2)
            p = min(cvr * day_cvr_noise, 0.6) if cvr > 0 else 0.0
            orders = int(rng.binomial(clicks, p)) if clicks and p > 0 else 0
            units = orders + int(rng.binomial(orders, 0.08)) if orders else 0
            sales = round(units * prices[ai] * rng.normal(1.0, 0.01), 2) if units else 0.0
            ntb = int(rng.binomial(orders, 0.58)) if orders else 0
            # reported (unsettled) values
            f = settle_factor(d)
            r_orders = int(round(orders * f))
            r_units = int(round(units * f))
            r_sales = round(sales * f, 2)
            r_ntb = int(round(ntb * f))
            row = dict(date=d.isoformat(), ad_type="SP", campaign=camp, match_type=match,
                       search_term=term, asin=PRODUCTS[ai][0], impressions=impressions,
                       clicks=clicks, spend=spend, orders=r_orders, units=r_units,
                       sales=r_sales, ntb_orders=r_ntb, attribution_window="7d")
            st_rows.append(row)
            truth_rows.append({**row, "orders": orders, "units": units, "sales": sales, "ntb_orders": ntb})
    write_csv("search_terms_daily.csv", st_rows)

    # ---------- SB campaign daily ----------
    sb_rows, sb_truth = [], []
    for d in daterange(START, END):
        dm = demand_mult(d)
        sb_cpc_noise = rng.lognormal(-0.35**2 / 2, 0.35) * (1.6 if d in DEAL_DAYS else 1.0)
        for camp, ai, base_clicks, cvr, cpc in SB_CAMPAIGNS:
            clicks = int(rng.poisson(base_clicks * dm * (3.0 if d in DEAL_DAYS else 1.0)))
            impressions = int(clicks / max(rng.normal(0.0035, 0.0005), 0.0015)) if clicks else 0
            spend = round(clicks * max(cpc * sb_cpc_noise * rng.normal(1.0, 0.08), 0.2), 2)
            orders = int(rng.binomial(clicks, min(cvr * rng.lognormal(0, 0.25), 0.6))) if clicks else 0
            units = orders
            sales = round(units * prices[ai] * rng.normal(1.05, 0.03), 2) if units else 0.0
            ntb = int(rng.binomial(orders, 0.70)) if orders else 0
            # SB uses 14d window; settles slower — reuse factors stretched
            age = (AS_OF - d).days
            f = 1.0 if age > 12 else max(0.80, 1 - 0.18 * (13 - age) / 12)
            row = dict(date=d.isoformat(), ad_type="SB", campaign=camp, match_type="",
                       search_term="", asin=PRODUCTS[ai][0], impressions=impressions,
                       clicks=clicks, spend=spend, orders=int(round(orders * f)),
                       units=int(round(units * f)), sales=round(sales * f, 2),
                       ntb_orders=int(round(ntb * f)), attribution_window="14d")
            sb_rows.append(row)
            sb_truth.append({**row, "orders": orders, "units": units, "sales": sales, "ntb_orders": ntb})

    # ads_daily = SP aggregated per campaign/asin/day + SB rows
    agg: dict[tuple, dict] = {}
    for r in st_rows:
        k = (r["date"], r["campaign"], r["asin"])
        a = agg.setdefault(k, dict(date=r["date"], ad_type="SP", campaign=r["campaign"], asin=r["asin"],
                                   impressions=0, clicks=0, spend=0.0, orders=0, units=0, sales=0.0,
                                   ntb_orders=0, attribution_window="7d"))
        for f_ in ("impressions", "clicks", "orders", "units", "ntb_orders"):
            a[f_] += r[f_]
        a["spend"] = round(a["spend"] + r["spend"], 2)
        a["sales"] = round(a["sales"] + r["sales"], 2)
    ads_rows = list(agg.values()) + [
        {k: v for k, v in r.items() if k not in ("match_type", "search_term")} for r in sb_rows
    ]
    ads_rows.sort(key=lambda r: (r["date"], r["ad_type"], r["campaign"]))
    write_csv("ads_daily.csv", ads_rows)

    # ---------- store sales (SP-API) — uses TRUE ad sales, organic on top ----------
    true_ad_sales_by_day: dict[str, float] = {}
    for r in truth_rows + sb_truth:
        true_ad_sales_by_day[r["date"]] = true_ad_sales_by_day.get(r["date"], 0.0) + r["sales"]
    store_rows = []
    for d in daterange(START, END):
        if d in MISSING_SALES_DAYS:
            continue
        ad_share = float(np.clip(rng.normal(0.42, 0.04), 0.3, 0.55))
        total = round(true_ad_sales_by_day[d.isoformat()] / ad_share, 2)
        units = int(total / 30.5)
        store_rows.append(dict(date=d.isoformat(), total_sales=total, units_ordered=units,
                               sessions=int(units / 0.11)))
    write_csv("store_sales_daily.csv", store_rows)

    # ---------- hourly SP spend stream 2026-11-23..29 ----------
    sp_spend_by_day: dict[str, float] = {}
    for r in st_rows:
        sp_spend_by_day[r["date"]] = round(sp_spend_by_day.get(r["date"], 0.0) + r["spend"], 2)
    hourly = []
    for d in daterange(date(2026, 11, 23), END):
        total = sp_spend_by_day[d.isoformat()]
        w = np.array([0.4, 0.3, 0.25, 0.25, 0.3, 0.5, 0.9, 1.3, 1.5, 1.6, 1.6, 1.6,
                      1.5, 1.4, 1.4, 1.5, 1.6, 1.8, 2.0, 2.1, 2.0, 1.6, 1.1, 0.7])
        w = w * rng.normal(1, 0.05, 24)
        w = w / w.sum()
        parts = np.round(total * w, 2)
        parts[-1] = round(total - parts[:-1].sum(), 2)
        # restatement: hours 9 and 18 originally over-reported, then corrected
        corrections = {9: round(float(rng.uniform(4, 9)), 2), 18: round(float(rng.uniform(3, 7)), 2)}
        for h in range(24):
            if d == date(2026, 11, 26) and h == 3:
                continue  # missing hour: no data, NOT zero spend
            amt = float(parts[h]) + corrections.get(h, 0.0)
            hourly.append(dict(date=d.isoformat(), hour=h, ad_type="SP", spend=round(amt, 2),
                               record_type="original"))
        for h, c in corrections.items():
            hourly.append(dict(date=d.isoformat(), hour=h, ad_type="SP", spend=-c,
                               record_type="restatement"))
    hourly.sort(key=lambda r: (r["date"], r["hour"], r["record_type"]))
    write_csv("hourly_spend.csv", hourly)

    # ---------- cohorts (new-to-brand customers, 180-day horizon) ----------
    cohorts = [
        dict(cohort_month="2026-03", new_customers=1840, orders_180d=2650, revenue_180d=79_420.00),
        dict(cohort_month="2026-04", new_customers=2015, orders_180d=2890, revenue_180d=86_110.00),
        dict(cohort_month="2026-05", new_customers=1930, orders_180d=2760, revenue_180d=82_950.00),
    ]
    write_csv("cohorts_180d.csv", cohorts)

    # ---------- Laurence account changes ----------
    changes = [
        dict(date="2026-11-02", change_type="keyword_paused", campaign="SP | Measuring Cups | Broad",
             target="cheap measuring cups", old_value="enabled", new_value="paused",
             reason="CVR below breakeven at current CPC"),
        dict(date="2026-11-09", change_type="bid_change", campaign="SP | Measuring Cups | Exact",
             target="measuring cups", old_value="1.05", new_value="0.79", reason="CPC above ceiling"),
        dict(date="2026-11-09", change_type="bid_change", campaign="SP | Measuring Cups | Exact",
             target="measuring cups and spoons set", old_value="1.10", new_value="0.83", reason="CPC above ceiling"),
        dict(date="2026-11-09", change_type="bid_change", campaign="SP | Measuring Cups | Broad",
             target="stainless measuring cups", old_value="1.02", new_value="0.77", reason="CPC above ceiling"),
        dict(date="2026-11-12", change_type="negative_keyword_added", campaign="SP | Knife | Broad",
             target="japanese chef knife", old_value="", new_value="negative exact", reason="no sales after 300+ clicks"),
        dict(date="2026-11-18", change_type="keyword_added", campaign="SP | Skillet | Exact",
             target="cast iron frying pan", old_value="", new_value="1.20", reason="high SQP purchase share"),
    ]
    write_csv("account_changes.csv", changes)

    # ---------- BYO: Amazon-console-style SP search term report, Oct 2026 ----------
    byo = {}
    for r in truth_rows:
        if not r["date"].startswith("2026-10"):
            continue
        k = (r["campaign"], r["search_term"], r["match_type"])
        a = byo.setdefault(k, dict(impr=0, clicks=0, spend=0.0, sales=0.0, orders=0, units=0))
        a["impr"] += r["impressions"]; a["clicks"] += r["clicks"]; a["spend"] += r["spend"]
        a["sales"] += r["sales"]; a["orders"] += r["orders"]; a["units"] += r["units"]
    byo_rows = []
    for (camp, term, match), a in sorted(byo.items()):
        acos = f"{a['spend'] / a['sales'] * 100:.2f}%" if a["sales"] else ""
        roas = f"{a['sales'] / a['spend']:.2f}" if a["spend"] else ""
        byo_rows.append({
            "Start Date": "Oct 01, 2026", "End Date": "Oct 31, 2026",
            "Campaign Name": camp, "Ad Group Name": camp.split(" | ")[1],
            "Match Type": match.upper(), "Customer Search Term": term,
            "Impressions": a["impr"], "Clicks": a["clicks"],
            "Click-Thru Rate (CTR)": f"{a['clicks'] / a['impr'] * 100:.2f}%" if a["impr"] else "",
            "Cost Per Click (CPC)": f"${a['spend'] / a['clicks']:.2f}" if a["clicks"] else "",
            "Spend": f"${a['spend']:.2f}",
            "7 Day Total Sales ": f"${a['sales']:.2f}",
            "Total Advertising Cost of Sales (ACOS) ": acos,
            "Total Return on Advertising Spend (ROAS)": roas,
            "7 Day Total Orders (#)": a["orders"], "7 Day Total Units (#)": a["units"],
            "7 Day Conversion Rate": f"{a['orders'] / a['clicks'] * 100:.2f}%" if a["clicks"] else "",
        })
    write_csv("byo_amazon_search_term_report_2026-10.csv", byo_rows)

    meta = dict(brand="Northwind Kitchen", data_start=START.isoformat(), data_end=END.isoformat(),
                pulled_on=AS_OF.isoformat(), seed=SEED, marketplace="US", currency="USD",
                notes="Synthetic data. Last 6 days unsettled. See scripts/build_fixtures.py docstring.")
    (OUT / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")


def write_csv(name: str, rows: list[dict]) -> None:
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
