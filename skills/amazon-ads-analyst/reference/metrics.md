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
