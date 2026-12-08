"""Check the formulas the skill teaches against the fixtures (values match evals/dev.yaml)."""
import pytest

from mock_mcp import data


def _sp(start: str, end: str) -> dict:
    return data.get_ad_performance(start, end, ad_type="SP", grain="total")[0]


def test_roas_from_totals_not_daily_average():
    t = _sp("2026-10-01", "2026-10-31")
    assert t["sales"] / t["spend"] == pytest.approx(1.80, abs=0.02)
    days = data.get_ad_performance("2026-10-01", "2026-10-31", ad_type="SP")
    import pandas as pd
    df = pd.DataFrame(days).groupby("date")[["sales", "spend"]].sum()
    assert (df.sales / df.spend).mean() == pytest.approx(2.25, abs=0.03)  # the trap value differs


def test_cpc_from_totals():
    t = _sp("2026-10-01", "2026-10-31")
    assert t["spend"] / t["clicks"] == pytest.approx(1.29, abs=0.01)


def test_breakeven_roas_bamboo_board():
    p = {r["asin"]: r for r in data.get_sales_and_products("2026-10-01", "2026-10-01")["products"]}["B0NWK00004"]
    cm2_pct = (p["listing_price"] - p["amazon_fees"] - p["cogs"]) / p["listing_price"]
    assert 1 / cm2_pct == pytest.approx(4.55, abs=0.05)


def test_vendor_cm2_divides_by_listing_price():
    p = {r["asin"]: r for r in data.get_sales_and_products("2026-10-01", "2026-10-01")["products"]}["B0NWK00006"]
    cm2 = p["wholesale_price"] * (1 - p["trade_terms"]) - p["cogs"]
    assert cm2 / p["listing_price"] == pytest.approx(0.22, abs=0.001)


def test_hourly_sum_includes_restatements():
    rows = data.get_hourly_traffic("2026-11-24")
    assert sum(r["spend"] for r in rows) == pytest.approx(648.09, abs=0.05)


def test_breakeven_and_target_cac():
    c = data.get_profit_and_customers()["new_customer_cohorts"]
    buyers = sum(r["new_customers"] for r in c)
    orders = sum(r["orders_180d"] for r in c)
    revenue = sum(r["revenue_180d"] for r in c)
    big_l, aov, ltv = (orders - buyers) / buyers, revenue / orders, revenue / buyers
    assert aov * 0.30 * (1 + big_l) == pytest.approx(12.89, rel=0.015)
    assert ltv * 0.30 / 3 == pytest.approx(4.30, rel=0.015)
