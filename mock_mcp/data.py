"""Read-only data access over fixtures/, shared by the MCP server and the API eval runner.

Rules: return raw rows or plain sums. Never return precomputed ratios (ROAS, ACOS, CPC...).
"""
from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any

import pandas as pd

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"
SUM_COLS = ["impressions", "clicks", "spend", "orders", "units", "sales", "ntb_orders"]


@cache
def _csv(name: str) -> pd.DataFrame:
    return pd.read_csv(FIXTURES / name)


def _records(df: pd.DataFrame) -> list[dict[str, Any]]:
    df = df.astype(object).where(df.notna(), None)
    return json.loads(df.to_json(orient="records"))


def _window(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    return df[(df["date"] >= start) & (df["date"] <= end)]


def _totals(df: pd.DataFrame, by: list[str]) -> list[dict[str, Any]]:
    cols = [c for c in SUM_COLS if c in df.columns]
    g = df.groupby(by, dropna=False)
    out = g[cols].sum().reset_index()
    out["spend"] = out["spend"].round(2)
    out["sales"] = out["sales"].round(2)
    out["days"] = g["date"].nunique().values
    return _records(out)


def get_data_freshness() -> dict[str, Any]:
    meta = json.loads((FIXTURES / "meta.json").read_text())
    return {k: meta[k] for k in ("brand", "marketplace", "currency", "data_start", "data_end", "pulled_on")}


def get_ad_performance(start: str, end: str, ad_type: str | None = None, campaign: str | None = None,
                       asin: str | None = None, grain: str = "day") -> list[dict[str, Any]]:
    df = _window(_csv("ads_daily.csv"), start, end)
    if ad_type:
        df = df[df["ad_type"] == ad_type.upper()]
    if campaign:
        df = df[df["campaign"] == campaign]
    if asin:
        df = df[df["asin"] == asin]
    if grain == "total":
        return _totals(df, ["ad_type", "attribution_window"])
    return _records(df.sort_values(["date", "ad_type", "campaign", "asin"]))


def get_search_terms(start: str, end: str, term: str | None = None, campaign: str | None = None,
                     grain: str = "day") -> list[dict[str, Any]]:
    df = _window(_csv("search_terms_daily.csv"), start, end)
    if term:
        df = df[df["search_term"].str.lower() == term.lower()]
    if campaign:
        df = df[df["campaign"] == campaign]
    if grain == "total":
        return _totals(df, ["search_term", "campaign", "asin", "attribution_window"])
    return _records(df.sort_values(["date", "campaign", "search_term"]))


def get_sales_and_products(start: str, end: str) -> dict[str, Any]:
    sales = _window(_csv("store_sales_daily.csv"), start, end)
    return {"products": _records(_csv("products.csv")), "store_sales_daily": _records(sales)}


def get_hourly_traffic(date: str) -> list[dict[str, Any]]:
    df = _csv("hourly_spend.csv")
    return _records(df[df["date"] == date].sort_values(["hour", "record_type"]))


def get_profit_and_customers() -> dict[str, Any]:
    return {"new_customer_cohorts": _records(_csv("cohorts_180d.csv"))}


def get_account_changes(start: str, end: str) -> list[dict[str, Any]]:
    return _records(_window(_csv("account_changes.csv"), start, end))
