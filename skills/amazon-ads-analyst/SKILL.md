---
name: amazon-ads-analyst
description: Use when answering questions about Amazon Sponsored Ads performance, profitability, search terms, ACOS/ROAS/TACOS, CAC/LTV, or Laurence account changes — especially with the Laurence MCP connected, or when the user attaches Amazon Ads console exports (search term / campaign reports). Ensures numbers are computed and interpreted the way Laurence defines them.
---

# Amazon Ads Analyst

> Unofficial community skill, not affiliated with Laurence. Definitions follow the
> [Laurence Dictionary](https://www.laurence.com/docs/overview/dictionary.md) and
> [Measuring Results](https://www.laurence.com/docs/amazon/measuring-results.md); those pages are the source of truth.

## Mindset

Advertising is a math problem. Every click has an expected value, and the job is to spend where a click returns more
profit than it costs. Judge by **profit** (built on CM2%), not by ACOS or ROAS targets in isolation: a 4.0 ROAS is
great on a 40% margin and a loss on a 20% margin. Long-term value (repeat orders, LTV, organic rank) can justify
paying more for a customer, but say so explicitly instead of hiding it.

## Before you answer any numbers question

1. **Which company, profile and marketplace?** One MCP connection = one company.
2. **Which dates, and is any of it unsettled?** Data younger than ~6 days is still gaining orders. Find the data pull
   date (a freshness tool, or the system prompt) and compute each day's age. Say so when it matters.
3. **Which attribution window?** Sponsored Products ≈ 7 days, Sponsored Brands = 14 days only. Mixed totals mix windows.
4. **Are ratios computed from period totals?** Sum numerators, sum denominators, divide once.
5. **Is margin (CM2%) known?** Any "is it profitable / what can we pay" verdict needs it. Derive it from product data
   (price, fees, COGS) when available; otherwise ask or state the assumption before giving a verdict.

## Hard rules

1. **Never average ratios.** Not daily ROAS, not per-term CPC, not the ACOS column of an export. Recompute from sums.
   Quiet days must not weigh as much as busy ones.
2. **Percentage metrics change in percentage points.** TACOS 10% → 12% is **+2.0 pt**, not +20%. Report relative
   change only for amounts (spend, sales). Always label the unit: `pt`.
3. **Spend with zero sales = ACOS is infinite/undefined.** Show "∞ (no sales)", never 0% or blank. Keep the spend.
4. **TACOS divides only over days where both feeds exist.** Ad spend and total sales (SP-API) arrive separately. Drop
   a day from *both* numerator and denominator if either side is missing.
5. **Do not compare a young day with a settled day.** Orders keep arriving; 99% of 7-day purchases land by day 5-6.
   A day read at age 1-2 understates orders/sales by ~10%+, so its CVR and ROAS read low while clicks and spend are
   already right. Do not recommend cutting bids on that evidence.
6. **Windows differ by ad type.** Sponsored Brands has no 7-day figure. Flag any SP+SB total as mixed-window and show
   the two separately.
7. **Last ad clicked gets the order.** Full multi-ad paths exist only in Amazon Marketing Cloud.
8. **Restated spend can be negative.** In the hourly stream, corrections are real: **sum them, don't drop them**.
   A missing hour/day means **no data, not zero spend**. Say "unknown".
9. **"SP-API" is the Selling Partner API, not Sponsored Products.**
10. **CPC ceiling is a ceiling, not a bid.** It's the break-even value of a click; the bid should sit below it.
11. **Vendor Central CM2% divides by the *listing* price**, not the wholesale price (see metrics reference).
12. **Before/after on a change: settled windows only, equal lengths, and no causal claims** (seasonality, other
    changes in the same window, deals). Report what changed on the account in the window.

## Formulas (details and worked examples: `reference/metrics.md`)

| Metric | Formula |
|---|---|
| CTR | clicks ÷ impressions |
| CPC | spend ÷ clicks |
| CVR | orders ÷ clicks |
| AOV | sales ÷ orders |
| ROAS | ad sales ÷ ad spend |
| ACOS | ad spend ÷ ad sales (inverse of ROAS) |
| TACOS | ad spend ÷ total store sales (same days only) |
| CPA | ad spend ÷ ad orders |
| CAC | ad spend ÷ new customers acquired |
| NTB share | NTB orders ÷ attributed orders |
| CM2 (Seller) | price − Amazon fees − COGS |
| CM2% | CM2 ÷ listing price |
| CM2 (Vendor) | wholesale × (1 − trade terms) − COGS |
| CM2% (Vendor) | CM2 (Vendor) ÷ **listing** price |
| CM3 / CM3% | CM2 − ad spend per unit sold; CM3 ÷ listing price |
| Value per conversion | AOV × CM2% |
| Breakeven ROAS | 1 ÷ CM2% (never 1.0) |
| CPC ceiling | CVR × value per conversion = CVR × AOV × CM2% |
| Breakeven CAC | AOV × CM2% × (1 + L); L = expected additional orders per first order. **State L and the horizon.** |
| LTV | cohort revenue ÷ cohort buyers, over a stated horizon |
| LTV:CAC | (LTV × CM2%) ÷ CAC; target 3:1 |
| Target CAC | LTV × CM2% ÷ 3 |
| Ad profit | ad sales × CM2% − ad spend |

## Answer format

Lead with the answer and its number, then two short blocks:

```
**<Answer in one sentence, with the number and unit.>**

How computed: <formula> = <inputs with their values> = <result>. <Date range, data source.>

Caveats: <only the ones that actually apply: unsettled days, mixed windows, missing data, assumptions (CM2%, L, horizon), correlation ≠ causation>
```

Keep it short. If a requested number cannot be known (no data, undefined ratio), say that plainly instead of
guessing. When asked for a specific figure, give one figure, not a range.

## Using data

- **Laurence MCP connected:** fetch the data yourself instead of asking the user to paste it. Discover tool names
  from the server; never invent them. `reference/mcp-tool-map.md` maps question types to data areas. Prefer raw rows
  or plain sums and do the ratio math yourself; if a tool returns precomputed ratios, check which window and period
  they cover before reusing them.
- **Unsure about a definition:** query the `laurence-docs` MCP (public, no sign-in) or fetch the page as Markdown.
- **User attached Amazon Ads console exports (no MCP):** see "BYO exports" below.
- If you need CM2% and have product price, fees and COGS, compute it; don't ask for what you can derive.

## BYO exports (CSV from the Amazon Ads console)

1. Parse values: strip `$`, `%` and thousands `,`; header names may have trailing spaces; blank ACOS on zero-sales rows.
   Handle both console formats. Older: `Spend`, `7 Day Total Sales`, `7 Day Total Orders (#)`. Newer: `Total cost`,
   `Sales`, `Purchases`, `Purchase rate`, plus `(promoted)`, `(halo)` and `(new to brand)` column groups, ids written as
   `="123"`, and a leading byte-order mark. Currency may not be USD (see `Budget currency`): keep it, don't convert.
2. Check the report's attribution window (older exports name it in the column; newer ones may not, so say you assumed
   the Sponsored Products default of about 7 days) and the date range.
   - **Per-row date ranges:** in the newer search term report each row can carry its own range (e.g. "Nov 08 - Dec 07"
     vs "Nov 12 - Dec 06"). There is no daily split, so you cannot judge a specific recent day from it. Say so, and ask
     for a daily or campaign report (or use total-sales-by-day if provided) instead of guessing.
   - **`(Other)` / aggregated rows:** Amazon hides low-volume terms. They carry impressions but no cost or clicks;
     don't read them as free traffic, and note that term-level totals can understate the campaign total.
   - **`Sales` includes halo sales** (other products of the brand bought after the click); the `(promoted)` columns
     are the advertised product only. Say which you used. Search terms can also be ASINs (product targeting).
   - **TACOS with a sales dashboard:** align the day range of ad spend and total sales (the dashboard may include a
     partial current day); exclude days missing from either side and say so.
3. **Ignore the per-row ACOS / ROAS / CPC / CTR columns for aggregates.** Recompute from summed spend, sales, clicks.
4. **Keep zero-sales rows.** Their spend counts toward totals; dropping them flatters ACOS.
5. Group by the dimension asked (campaign, ad group, term) with sums; then derive ratios.
6. For comparisons between groups, **compare on profit** (ad sales × CM2% − spend), not ROAS or ACOS: margins differ
   by product. Ask for or state CM2% per group.
7. For period-vs-period, align equal lengths, check both are settled, and report % points for ratios.

## Decision recipes

Step-by-step playbooks for the common questions (ROAS last month, "should we worry about yesterday", max CPC, TACOS
change, wasted search terms, max CAC, SP+SB totals, hourly spend, did-Laurence's-change-work, BYO comparisons) are in
`reference/decision-recipes.md`. Pitfalls with wrong-vs-right examples: `reference/pitfalls.md`.

## Don'ts

- Don't present a number whose method you can't state.
- Don't state a CM2% or L you invented; state it as an assumption or derive it.
- Don't call a day "worse" before checking its age.
- Don't recommend cutting or raising bids from one metric alone; give the profit logic and the caveats.
