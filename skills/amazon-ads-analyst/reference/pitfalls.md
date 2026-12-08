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
