"""[MOCK] Local read-only MCP server over fixtures/, shaped like Laurence's data areas.

Run: python mock_mcp/server.py   (stdio transport)
Not affiliated with Laurence. Tool names here are our own; the real server's are discovered at runtime.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:  # mcp >= 2 renamed FastMCP to MCPServer
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:
    from mcp.server.fastmcp import FastMCP

from mock_mcp import data

mcp = FastMCP("laurence-mock")


@mcp.tool()
def get_ad_performance(start: str, end: str, ad_type: str | None = None, campaign: str | None = None,
                       asin: str | None = None, grain: str = "day") -> list[dict[str, Any]]:
    """[MOCK] Ad performance (Sponsored Products 'SP' and Sponsored Brands 'SB') per campaign/ASIN/day.

    Dates are YYYY-MM-DD, inclusive. grain='day' returns raw rows; grain='total' returns plain sums
    per ad type (impressions, clicks, spend, orders, units, sales, ntb_orders). No ratios are returned.
    Each row carries its attribution_window.
    """
    return data.get_ad_performance(start, end, ad_type, campaign, asin, grain)


@mcp.tool()
def get_search_terms(start: str, end: str, term: str | None = None, campaign: str | None = None,
                     grain: str = "day") -> list[dict[str, Any]]:
    """[MOCK] Search-term report (Sponsored Products): what shoppers searched, with clicks, spend and sales.

    Dates are YYYY-MM-DD, inclusive. grain='day' returns raw per-day rows; grain='total' returns plain sums
    per search term and campaign. No ratios are returned.
    """
    return data.get_search_terms(start, end, term, campaign, grain)


@mcp.tool()
def get_sales_and_products(start: str, end: str) -> dict[str, Any]:
    """[MOCK] Product catalog (price, Amazon fees, COGS, Vendor Central wholesale price and trade terms)
    plus total store sales per day (SP-API style, all channels). Days without data are simply absent."""
    return data.get_sales_and_products(start, end)


@mcp.tool()
def get_hourly_traffic(date: str) -> list[dict[str, Any]]:
    """[MOCK] Hourly Sponsored Products spend for one day (YYYY-MM-DD), as streamed.
    record_type is 'original' or 'restatement'. Hours with no row have no data."""
    return data.get_hourly_traffic(date)


@mcp.tool()
def get_profit_and_customers() -> dict[str, Any]:
    """[MOCK] New-customer cohorts with 180-day orders and revenue (from a clean-room style query)."""
    return data.get_profit_and_customers()


@mcp.tool()
def get_account_changes(start: str, end: str) -> list[dict[str, Any]]:
    """[MOCK] Changes Laurence made to the account (pauses, bid changes, negatives, new keywords) with reasons."""
    return data.get_account_changes(start, end)


@mcp.tool()
def get_data_freshness() -> dict[str, Any]:
    """[MOCK] When the data was pulled (pulled_on) and the date range available."""
    return data.get_data_freshness()


if __name__ == "__main__":
    mcp.run()
