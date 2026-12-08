# Amazon Ads Analyst (unofficial; definitions follow Laurence's public docs)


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



---

<!-- reference: decision-recipes.md -->
# Decision recipes

Numbered playbooks. Always finish with the answer format from SKILL.md (answer → How computed → Caveats).

## S1. "What was our ROAS / ACOS / CPC last month?"
1. Get the pull date and the exact date range; check no day is < 6 days old (else flag it).
2. Fetch raw rows or period totals for the right ad type (SP vs SB) and filter (campaign/ASIN) asked.
3. Sum sales and spend (and clicks for CPC) over the period.
4. ROAS = Σsales ÷ Σspend; ACOS = Σspend ÷ Σsales; CPC = Σspend ÷ Σclicks. **Never mean the daily values.**
5. State window (SP 7d / SB 14d) and the period in "How computed".

## S2. "Yesterday's ROAS dropped. Should we worry?"
1. Get the pull date. Compute each day's age.
2. If the day is < 6 days old: it is unsettled. Orders/sales are still arriving; clicks and spend are already right,
   so CVR and ROAS read low (a day at age 2 understates purchases by ~8-10%+).
3. Do not compare it with a settled day. Do not cut bids on this evidence.
4. Compare settled-to-settled (e.g. last full settled week vs the week before), or re-check in 5-6 days.
5. Answer: "Probably not yet a real drop; wait / compare settled days," with the evidence.

## S3. "Is a 4.0 ROAS good?"
1. Get the product's price, Amazon fees and COGS (products/margins tool). If missing, ask or state an assumed CM2%.
2. CM2 = price − fees − COGS; CM2% = CM2 ÷ price. (Vendor: wholesale×(1−terms) − COGS, ÷ **listing** price.)
3. Breakeven ROAS = 1 ÷ CM2%.
4. Compare: ROAS above breakeven → profitable on ad sales; below → loses money on ad sales alone.
5. Mention LTV/organic-rank effects only as caveats ("before any repeat-purchase or organic effects").

## S4. "How much can we pay per click on <term>?"
1. Pull the term's clicks, orders, sales for a settled period (≥ ~6 days old), enough clicks to be meaningful.
2. CVR = Σorders ÷ Σclicks; AOV = Σsales ÷ Σorders; CM2% from the product the term sells.
3. CPC ceiling = CVR × AOV × CM2%.
4. Compare with actual CPC (Σspend ÷ Σclicks). Ceiling − CPC = margin per click; negative = overpaying.
5. State plainly: the ceiling is **not** a bid; the bid goes below it.

## S5. "TACOS / CVR went from X to Y. How much?"
1. Compute each period's ratio from totals (TACOS: only days present in both feeds; list excluded days).
2. Difference = Y − X, reported in **pt**. Optionally add the relative change, clearly labelled.
3. Check both periods are settled and equal-ish in length; mention events (deals) in either period.

## S6. "Which search terms are wasting money?"
1. Aggregate by term over a settled period: Σspend, Σclicks, Σsales.
2. Filter sales = 0 and spend > 0; rank by spend descending, with each spend value.
3. ACOS for these is ∞/undefined, not 0.
4. Suggest a threshold (e.g. min clicks, or spend ≥ ~1-2× value per conversion) before negating, and exclude very
   recent days. Mention that negating is a judgement; check LTV/brand terms.

## S7. "What's our max CAC?"
1. Get cohorts: buyers, orders, revenue over a stated horizon (e.g. 180 days). Sum across cohorts.
2. L = (orders − buyers) ÷ buyers; AOV = Σrevenue ÷ Σorders; LTV = Σrevenue ÷ Σbuyers.
3. CM2%: from products or user; if unknown, state the assumption (the user may give it).
4. Breakeven CAC = AOV × CM2% × (1 + L). Target CAC (3:1) = LTV × CM2% ÷ 3.
5. State the horizon and CM2%; note a longer horizon raises the ceiling.

## S8. "Sum up SP + SB performance"
1. Pull SP and SB separately; note windows (SP 7d, SB 14d).
2. Report each ROAS/ACOS from its own totals.
3. If you also give the combined figure (Σsales ÷ Σspend over both), label it as mixing 7-day and 14-day windows.

## S9. "Hourly spend shows a negative number" / "What did we spend 3-4am?"
1. Fetch hourly rows for the day, including `restatement` records.
2. Day total = sum of **all** rows (originals + restatements). Don't filter negatives.
3. If an hour has no row: it's "no data", not $0. Say the hour total is unknown and how it affects the day total
   (day total excludes that hour).

## S10. "What did Laurence change, and did it work?"
1. Fetch the account-changes data for the period; list date, change, target and the stated reason.
2. Pick equal-length windows before and after the change date, both settled (≥ ~6 days old).
3. Compute ad profit for each window for the affected campaigns: Σsales × CM2% − Σspend; delta = post − pre.
4. Caveats: before/after isn't causal; list other changes, deals/events and seasonality in the windows.
5. Conclude with what the numbers show (spend fell, loss narrowed, etc.), not "it worked because of the change".

## BYO. Attached Amazon Ads console CSVs
1. Parse: strip `$ % ,`, trim header spaces, parse dates; note the attribution column (e.g. "7 Day Total Sales").
2. Totals: Σspend, Σsales, Σclicks, Σorders from rows (ignore the per-row ratio columns; keep zero-sales rows).
3. Ratios from totals. ACOS = Σspend ÷ Σsales.
4. Comparing groups (ad groups, campaigns, products): ask for/derive CM2% for each; ad profit = sales × CM2% − spend;
   rank by profit, show ROAS vs breakeven ROAS as support.
5. Period vs period: both files aligned by length, ratios in pt, mention settlement for the newest period.
6. Tell the user what you assumed (CM2%, window).

## Anything else
Run the pre-answer checklist, derive ratios from sums, state assumptions, give one clear number.



---

<!-- reference: mcp-tool-map.md -->
# Laurence MCP: question → data area

The Laurence MCP is read-only and scoped to one company per connection. **Exact tool names must be discovered at
runtime** from the connected server (list its tools); the names below are areas, not tool names. This map is based on the
public [Connect with MCP](https://www.laurence.com/docs/laurence-for-agents/mcp.md) page; the live server is untested by this
project.

| Question type | Data area | Notes |
|---|---|---|
| Spend, ad sales, orders, ROAS, CPC by day/month; branded vs non-branded; placement; hourly traffic | Ad performance | Check window/ad type. Hourly stream is restated (sum corrections; gaps = no data). |
| What shoppers searched, cost and sales per search | Search terms | Aggregate by term over a settled period; zero-sales terms → ACOS ∞. |
| Total sales, daily revenue, BSR, product details, inventory, deals/coupons | Sales and products | Total sales are the TACOS denominator; align days with ads data. Price/fees/COGS give CM2%. |
| Campaigns, ad groups, keywords, negatives, which campaigns advertise a product | Campaigns and targeting | Use to map a term/campaign to a product. |
| Search volume, share of impressions/clicks/purchases | Market | Demand context; not account performance. |
| Margins, net profit, CAC, long-term customer value | Profit and customers | Source for CM2%, cohorts, L, LTV. |
| Keywords added/paused, bid changes, target history, KPI scorecard | What Laurence did | For "what changed / did it work". Pair with ad performance on settled windows. |
| Slack channel, call notes | Your account | Context only. |
| Where things are on the platform, what a number means | The platform | Definitions for platform numbers. |

## Usage rules
1. Discover tools at connection time; never invent names or arguments. Read each tool's description.
2. Confirm company/profile/marketplace first if the connection could see more than one.
3. Find the **data pull date** (freshness tool, or latest date returned) to judge settlement.
4. Prefer raw rows or plain sums; compute ratios yourself from totals. If a tool returns ratios, check their period and
   window before reusing, and don't average them.
5. Keep requests narrow (date range, filters) rather than pulling everything.
6. For definitions, use the public docs MCP at `https://www.laurence.com/docs/mcp` (`laurence-docs`) or fetch a page as
   Markdown by appending `.md`; the index is `https://www.laurence.com/docs/llms.txt`.
7. If the data you need isn't exposed, say so and ask the user for an export instead of guessing.



---

<!-- reference: metrics.md -->
# Metrics reference

Definitions follow the [Laurence Dictionary](https://www.laurence.com/docs/overview/dictionary.md), restated in our own
words. Worked examples use made-up numbers.

## Traffic and conversion

| Metric | Formula | Meaning | Worked example | Common misread |
|---|---|---|---|---|
| CTR | clicks ÷ impressions | Share of showings that get a click | 400 ÷ 100,000 = 0.40% | Averaging CTR across ads; use summed clicks and impressions |
| CPC | spend ÷ clicks | What you actually paid per click (can be below the bid) | $1,290 ÷ 1,000 = $1.29 | Averaging per-term CPCs; a cheap low-volume term gets equal weight |
| CVR | orders ÷ clicks | Share of clicks that become orders | 72 ÷ 1,000 = 7.2% | Young days understate it (orders still arriving) |
| AOV | sales ÷ orders | Revenue per order | $3,600 ÷ 72 = $50 | Averaging order values across campaigns |

## Return metrics

| Metric | Formula | Meaning | Worked example | Common misread |
|---|---|---|---|---|
| ROAS | ad sales ÷ ad spend | Sales per $1 of ads | $1,800 ÷ $1,000 = 1.8x | Averaging daily ROAS (a $50 day with 6x counts as much as a $2,000 day with 1.5x) |
| ACOS | ad spend ÷ ad sales | Spend as share of ad sales; inverse of ROAS | $1,000 ÷ $1,800 = 55.6% | Zero sales → infinite, not 0% |
| TACOS | ad spend ÷ total store sales | Ad cost as share of all sales, paid + organic | $1,000 ÷ $5,000 = 20% | Mixing days that have ads data but no sales data |
| CPA | ad spend ÷ ad orders | Cost per attributed order, new or repeat | $1,000 ÷ 72 = $13.89 | Treating it as CAC (CPA ≤ CAC) |
| CAC | ad spend ÷ new customers acquired | Cost to win one new customer | $1,000 ÷ 40 NTB = $25 | Using all orders instead of new customers |
| NTB share | NTB orders ÷ attributed orders | How much ad volume is new-to-brand (no order from the brand in the prior 12 months) | 41 ÷ 72 = 56.9% | Averaging per-campaign shares |

Attribution: Amazon credits an order to the **last ad clicked**. Default windows ≈ 7 days (Sponsored Products), 14 days
(Sponsored Brands, Sponsored Display). Sponsored Brands publishes no 7-day figure.

## Margin

| Metric | Formula | Meaning | Worked example |
|---|---|---|---|
| CM2 (Seller) | price − Amazon fees − COGS | Money per unit before ads | $34.99 − $10.40 − $16.90 = $7.69 |
| CM2% | CM2 ÷ listing price | Margin that prices every bid | $7.69 ÷ $34.99 = 22.0% |
| CM2 (Vendor) | wholesale × (1 − trade terms) − COGS | Per unit for 1P brands; no referral/FBA fees | $22 × 0.9 − $11 = $8.80 |
| CM2% (Vendor) | CM2 (Vendor) ÷ **listing** price | Divide by listing price because ad sales are reported at listing price | $8.80 ÷ $39.99 = 22.0% (not $8.80 ÷ $22 = 40%) |
| CM3 | CM2 − ad spend per unit sold | Per unit after ads. Not used to price bids | |
| CM3% | CM3 ÷ listing price | | |
| Value per conversion | AOV × CM2% | What one order is worth after costs; also the most you can pay for a customer who orders once | $50 × 22% = $11 |
| Breakeven ROAS | 1 ÷ CM2% | ROAS at which ads pay for themselves on ad sales alone | 1 ÷ 0.22 = 4.55x; 30% margin ≈ 3.3x |
| Ad profit | ad sales × CM2% − ad spend | Profit from ads before LTV effects | $1,800 × 0.22 − $1,000 = −$604 |

Common misreads: "breakeven ROAS is 1.0" (only at 100% margin); using margin of a different product; using wholesale
price as the denominator in Vendor Central.

## Click value

| Metric | Formula | Meaning | Worked example |
|---|---|---|---|
| CPC ceiling | CVR × value per conversion = CVR × AOV × CM2% | The most one click is worth. **Not a bid.** | 7.2% × $50 × 22% = $0.79 |

Compare actual CPC with the ceiling: CPC above the ceiling loses money on ad sales alone. A recommended bid sits
below the ceiling; the gap is the profit you want per click. Use settled data for CVR.

## Customers and spending limits

| Metric | Formula | Meaning | Worked example |
|---|---|---|---|
| L | additional orders ÷ first orders over a horizon | Expected extra orders per first order. From cohorts: (orders − buyers) ÷ buyers. State the horizon (e.g. 180 days) | 7,000 orders from 5,000 buyers → L = 0.40 |
| Breakeven CAC | AOV × CM2% × (1 + L) | Most you can pay to win one customer and still break even at that horizon | $50 × 30% × 1.4 = $21.00 |
| LTV | cohort revenue ÷ cohort buyers | Average revenue per new customer over a horizon | $250,000 ÷ 5,000 = $50.00 |
| LTV:CAC | (LTV × CM2%) ÷ CAC | Margin back per $1 of acquisition cost. Target 3:1 | ($50 × 30%) ÷ $5 = 3:1 |
| Target CAC | LTV × CM2% ÷ 3 | Most you can pay and still reach 3:1 | $50 × 30% ÷ 3 = $5.00 |

When the Dictionary is silent on L or horizon, **state your assumption** and the horizon; pool cohorts by summing
numerators and denominators (never average cohort-level averages). AOV for breakeven CAC is revenue per order across
the cohort unless stated otherwise: say which AOV you used.

## Change reporting

- Amounts (spend, sales, orders): (current − previous) ÷ previous.
- Percentages (TACOS, CVR, ACOS share): current − previous in **percentage points** (`pt`). 10% → 12% = +2.0 pt.



---

<!-- reference: pitfalls.md -->
# Pitfalls

Source: [Measuring Results](https://www.laurence.com/docs/amazon/measuring-results.md) and the
[Dictionary](https://www.laurence.com/docs/overview/dictionary.md), restated. Each pitfall: why it matters, wrong vs
right, how to detect it.

## 1. Averaging ratios

**Why:** An average gives a $40 day the same weight as a $2,000 day. Period ratios must be total ÷ total.
**Wrong:** daily ROAS values 6.0, 1.5, 1.4 → "average ROAS 2.97". **Right:** (sum of sales) ÷ (sum of spend) = 1.8.
**Detect:** you're about to call `mean()` / "average" on a column named ROAS, ACOS, CPC, CTR, CVR, or on per-term /
per-product / per-cohort ratios. Instead sum the base columns. Same for the ACOS column of a console export.

## 2. Percent vs percentage points

**Why:** A change in a metric that is already a percentage is a difference, not a ratio of ratios.
**Wrong:** TACOS 10% → 12% is "+20%". **Right:** **+2.0 pt** (you may add "i.e. 20% relative" only if clearly labelled).
**Detect:** the metric is TACOS, ACOS, CVR, CTR, NTB share, CM2%. Answer as `pt`.

## 3. Spend with zero sales

**Why:** Those are the terms wasting the most money. ACOS = spend ÷ 0 is infinite (and TACOS with zero total sales).
**Wrong:** "ACOS 0%" or blank/N/A. **Right:** "∞ (spend $812.40, 0 sales)". Rank wasteful terms by spend.
**Detect:** sales = 0 and spend > 0. Before negating, check clicks (a minimum such as 100+ clicks or spend ≥ 1-2× the
product's value per conversion — state your threshold) and that the days are settled; very recent zero-sales days may
just be late orders.

## 4. TACOS across mismatched days

**Why:** Ad spend (ads feed) and total sales (SP-API) have different schedules; a day with ads data but no sales data
inflates TACOS.
**Wrong:** all ad spend ÷ all available sales. **Right:** sum spend and sales **only over days where both exist**; say
which days were excluded.
**Detect:** compare the date lists of both feeds before dividing.

## 5. Unsettled (young) days

**Why:** Orders keep arriving for days. 99% of 7-day purchases land by 5-6 days after the click. A day read at age 2
understates 7-day purchases by about 8-10.5% (frozen-at-48h reports: 12-14% for purchases, 11-14% for sales).
Clicks and spend barely move (≤1%). So CVR and ROAS of a young day read low.
**Wrong:** "ROAS fell from 5.17 to 4.30 → cut bids." **Right:** the newest day is ~1 day old; wait until it settles or
compare settled-to-settled; no bid action on this evidence.
**Detect:** age = pull date − day. Age < 6 → unsettled. Needs the data pull date (freshness tool/system prompt). This
also applies to the recent end of any "last 7 days" window.

## 6. Mixed attribution windows

**Why:** SP ≈ 7-day, SB 14-day only (no 7-day figure). Adding SP and SB sums two different windows; the 7-day default
also credits the advertiser's other products.
**Wrong:** "Total ROAS 1.85" presented as one clean number. **Right:** give SP and SB separately, then the combined
figure labelled "mixed 7d/14d windows".
**Detect:** rows with different `attribution_window` values, or both ad types in one total.

## 7. Last-touch attribution

**Why:** One order is credited to one ad (the last clicked); other ads in the path get nothing. Per-campaign ROAS
therefore isn't incrementality. Full paths exist only in Amazon Marketing Cloud (results grouped at ~100+ shoppers).
**Right:** say "attributed to" rather than "caused by".

## 8. Restated and missing spend

**Why:** Amazon restates hourly traffic; corrections net to about −1% of spend and can be negative rows. Dropping them
overstates spend.
**Wrong:** filter `spend > 0` → overstates spend. **Right:** sum all rows, originals and restatements (e.g. $400.00 − $6.00 restated = $394.00).
**Missing hour/day:** no row means **no data**, not $0. Say "unknown / no data for that hour". Don't fill with 0 or an
interpolation unless asked, and then label it an estimate.
**Detect:** `record_type = restatement`, negative values, gaps in the 0-23 hour sequence.

## 9. "SP" ambiguity

"SP-API" is the **Selling Partner API** (source of total sales, catalog, fees), not Sponsored Products. "SP" in an ad
context is Sponsored Products.

## 10. CPC ceiling treated as a bid

**Why:** The ceiling is the break-even value of a click (CVR × AOV × CM2%). Bidding at it earns zero margin on ad
sales. The bid should sit below it by the profit you want per click (plus allowance for LTV if you justify it).
**Right:** "Ceiling $0.79; any bid should be set below this, not at it."

## 11. Vendor Central margin denominator

**Why:** Ad sales are reported at listing price, so CM2% must be per listing price. $22 wholesale, $39.99 listing,
CM2 $8.80 → CM2% = 22.0%, not 40%. That changes breakeven ROAS from 2.5 to 4.5.

## 12. Unsettled windows in before/after comparisons

**Why:** A change made 3 days ago can't be judged. Both windows must be settled, equal length, and ideally avoid
events (deals, holidays). Other changes in the same window confound the result.
**Right:** compute ad profit for both windows, say whether each is settled, list other account changes and events in
or near the windows, and say before/after is not proof of causality.

## 13. Dropping rows in console exports

Exports contain `$`/`%` strings, thousands separators, blank ACOS on zero-sales rows, trailing spaces in headers, and
sometimes a total row. Parse numerics, keep zero-sales rows, don't double count a total row, and note the date range.

## 14. Ignoring that margins differ

ROAS or ACOS ranking across products or ad groups is misleading when margins differ. Compare on ad profit
(ad sales × CM2% − spend) or on ROAS minus breakeven ROAS.

## 15. Inventing assumptions

Where data or docs are silent (CM2%, L, horizon, minimum clicks), state the assumption in the Caveats line and show how
the answer would change. Do not present an invented number as a fact.
