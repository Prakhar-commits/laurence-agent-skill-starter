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
