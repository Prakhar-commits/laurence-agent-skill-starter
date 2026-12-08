from mock_mcp import data


def test_october_sp_spend():
    rows = data.get_ad_performance("2026-10-01", "2026-10-31", ad_type="SP", grain="total")
    assert len(rows) == 1 and rows[0]["spend"] == 23953.54


def test_search_term_total_matches_ads():
    rows = data.get_search_terms("2026-10-01", "2026-10-31", grain="total")
    assert round(sum(r["spend"] for r in rows), 2) == 23953.54


def test_date_slice_and_missing_hour():
    assert {r["date"] for r in data.get_ad_performance("2026-10-05", "2026-10-06")} == {"2026-10-05", "2026-10-06"}
    assert 3 not in {r["hour"] for r in data.get_hourly_traffic("2026-11-26")}


def test_missing_store_sales_day_absent():
    days = {r["date"] for r in data.get_sales_and_products("2026-10-10", "2026-10-14")["store_sales_daily"]}
    assert "2026-10-12" not in days


def test_no_ratio_fields():
    rows = data.get_ad_performance("2026-10-01", "2026-10-02") + data.get_search_terms("2026-10-01", "2026-10-02")
    for r in rows:
        assert not {"roas", "acos", "cpc", "ctr", "cvr"} & {k.lower() for k in r}
