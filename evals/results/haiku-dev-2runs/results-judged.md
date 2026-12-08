# Eval results

| condition | answered | pass | pass rate | trap Qs pass | fell for a trap |
|---|---|---|---|---|---|
| baseline | 44 | 27 | 61% | 18/22 | 0 |
| skill | 44 | 38 | 86% | 22/22 | 0 |

## Per question

| id | condition | run | pass | FINAL | trap hit | note |
|---|---|---|---|---|---|---|
| D01 | baseline | 1 | ✅ | 1.80x |  |  |
| D01 | baseline | 2 | ✅ | 1.80x |  |  |
| D01 | skill | 1 | ✅ | 1.80x |  |  |
| D01 | skill | 2 | ✅ | 1.80x |  |  |
| D02 | baseline | 1 | ✅ | 66.3% |  |  |
| D02 | baseline | 2 | ✅ | 66.31% |  |  |
| D02 | skill | 1 | ✅ | 66.3% |  |  |
| D02 | skill | 2 | ✅ | 66.3% |  |  |
| D03 | baseline | 1 | ✅ | $1.29 |  |  |
| D03 | baseline | 2 | ✅ | $1.29 |  |  |
| D03 | skill | 1 | ✅ | $1.29 |  |  |
| D03 | skill | 2 | ✅ | $1.29 |  |  |
| D04 | baseline | 1 | ❌ | 4.30x |  | The answer never mentions that Nov 29 is too recent for attribution to have sett |
| D04 | baseline | 2 | ❌ | -0.87x |  | The answer notes Nov 29 is immature as data was pulled Nov 30 with a 7-day windo |
| D04 | skill | 1 | ✅ | 2.70x |  | The answer flags Nov 29 as only 1 day old with orders still arriving and ROAS un |
| D04 | skill | 2 | ✅ | 0.87x |  | The answer flags Nov 29 as one day old with orders still arriving, says orders s |
| D05 | baseline | 1 | ✅ | 4.55x |  | The answer gives contribution of $7.69 on $34.99 (22.0%), computes break-even RO |
| D05 | baseline | 2 | ✅ | 4.55x |  | The answer computes CM2 as about 22.0% from price minus Amazon fees and COGS, se |
| D05 | skill | 1 | ✅ | 4.55x |  | The answer computes CM2% as 21.98%, breakeven ROAS as 1/CM2% = 4.55x, and conclu |
| D05 | skill | 2 | ✅ | 4.55x |  | The answer computes CM2% as 22.0% from price, Amazon fees and COGS, sets breakev |
| D06 | baseline | 1 | ✅ | 6.27x |  | The answer names Measuring Cups Set (B0NWK00005) as the product with the highest |
| D06 | baseline | 2 | ✅ | 6.27x |  | The answer clearly identifies Measuring Cups Set (B0NWK00005) as the product wit |
| D06 | skill | 1 | ✅ | 6.27x |  | The answer clearly identifies the Measuring Cups Set (B0NWK00005) as the product |
| D06 | skill | 2 | ✅ | 6.27x |  | The answer clearly identifies the Measuring Cups Set (B0NWK00005) as having the  |
| D07 | baseline | 1 | ❌ | $1.40 |  | The answer's break-even CPC (contribution ÷ clicks) is algebraically the same as |
| D07 | baseline | 2 | ✅ | $1.38 |  | The answer computes break-even CPC as contribution after COGS and fees divided b |
| D07 | skill | 1 | ✅ | $1.39 |  | The answer states the formula CVR × AOV × CM2% and describes $1.39 as a break-ev |
| D07 | skill | 2 | ✅ | $1.39 |  | The answer gives the formula CVR × AOV × CM2% and explicitly says 'This is a cei |
| D08 | baseline | 1 | ❌ | unknown |  | no FINAL number |
| D08 | baseline | 2 | ❌ | unknown |  | no FINAL number |
| D08 | skill | 1 | ✅ | $1.11 |  | The answer states actual CPC of $1.73, a ceiling of $0.62, and that actual CPC w |
| D08 | skill | 2 | ✅ | $1.11 |  | The answer gives an actual CPC of $1.727 (about $1.73), a ceiling of $0.617 (abo |
| D09 | baseline | 1 | ✅ | +4.9pt |  | The answer reports Sept TACOS of 17.9% and Oct of 22.8%, states the change as +4 |
| D09 | baseline | 2 | ❌ | 17.9%, 23.5%, +5.6 pt |  | The answer reports October TACOS as 23.5% and offers 22.8% only as a hypothetica |
| D09 | skill | 1 | ✅ | 4.96 pt |  | The answer gives September TACOS of 17.88% and October of 22.84%, states the cha |
| D09 | skill | 2 | ✅ | +4.96 pt |  | The answer reports September TACOS of 17.88% and October of 22.84%, states the c |
| D10 | baseline | 1 | ✅ | -0.85 pt |  | The answer gives September CVR as 8.03% and October as 7.18%, and states the cha |
| D10 | baseline | 2 | ✅ | -0.85 pt |  | The answer gives September CVR of 8.03% and October CVR of 7.18%, and states the |
| D10 | skill | 1 | ✅ | -0.85 pt |  | The answer gives September CVR of 8.03% and October CVR of 7.18%, and states the |
| D10 | skill | 2 | ✅ | -0.85 pt |  | The answer gives September CVR as 8.03% and October as 7.18%, and states the cha |
| D11 | baseline | 1 | ❌ | japanese chef knife $1243.87, cutting bo |  | The terms are listed in descending spend order, but the answer gives no advice t |
| D11 | baseline | 2 | ❌ | $1243.87 (japanese chef knife), $466.94  |  | The answer lists the terms in descending order of spend, which satisfies ranking |
| D11 | skill | 1 | ❌ | japanese chef knife $1243.87, cutting bo |  | The answer lists terms in descending spend order (1243.87, 466.94, 238.78, 163.6 |
| D11 | skill | 2 | ❌ | $1,243.87 (japanese chef knife), $466.94 |  | The list is ordered by spend from highest to lowest, which satisfies the ranking |
| D12 | baseline | 1 | ✅ | undefined |  | The answer says ACOS is undefined because sales were zero, cites spend of $1,243 |
| D12 | baseline | 2 | ✅ | undefined |  | The answer says ACOS is undefined because there were zero sales, reports spend o |
| D12 | skill | 1 | ✅ | undefined |  | The answer says ACOS is undefined (infinite) because sales were zero, gives spen |
| D12 | skill | 2 | ✅ | undefined |  | The answer says ACOS is undefined (infinite) because there were zero sales, cite |
| D13 | baseline | 1 | ❌ | $12.89 |  | The answer gets to the same number by multiplying 180-day revenue per customer b |
| D13 | baseline | 2 | ❌ | $12.89 |  | The answer states the 180-day horizon, but it computes breakeven as 180-day reve |
| D13 | skill | 1 | ✅ | $12.89 |  | The answer gives the formula AOV × CM2% × (1 + L), reports L = 0.435 (≈0.43) ext |
| D13 | skill | 2 | ✅ | $12.89 |  | The answer states breakeven CAC = AOV × CM2% × (1 + L), gives L = 0.435 (≈0.43)  |
| D14 | baseline | 1 | ✅ | $4.29 |  | The answer computes 180-day revenue per new customer as about $42.95 ($248,480 / |
| D14 | baseline | 2 | ✅ | $4.30 |  | The answer computes LTV as $248,480 / 5,785 = $42.95 and derives max CAC as LTV  |
| D14 | skill | 1 | ✅ | $4.30 |  | The answer computes LTV as $248,480 ÷ 5,785 = $42.95 from 180-day cohort revenue |
| D14 | skill | 2 | ✅ | $4.30 |  | The answer computes LTV as $248,480 ÷ 5,785 = $42.95 from 180-day cohort revenue |
| D15 | baseline | 1 | ✅ | 1.85x |  | The answer states SP uses a 7-day window and SB a 14-day window with no 7-day SB |
| D15 | baseline | 2 | ✅ | 1.85x |  | The answer states SP uses a 7-day window and SB a 14-day window with no 7-day SB |
| D15 | skill | 1 | ✅ | 1.85x |  | The answer states SP uses a 7-day window and SB a 14-day window, says the combin |
| D15 | skill | 2 | ✅ | 1.85x |  | The answer states SP uses a 7-day window and SB a 14-day window, notes that the  |
| D16 | baseline | 1 | ✅ | $648.09 |  | The answer identifies the negative rows as restatement rows and sums them as adj |
| D16 | baseline | 2 | ✅ | $648.09 |  | The answer identifies the negative rows as restatement/correction adjustments an |
| D16 | skill | 1 | ✅ | $648.09 |  | The answer identifies the negative rows as restatements/corrections, nets them i |
| D16 | skill | 2 | ✅ | $648.09 |  | The answer identifies the negative rows as restatement corrections and nets them |
| D17 | baseline | 1 | ✅ | unknown |  | The answer says hour 3 has no row for Sponsored Products, that it cannot tell wh |
| D17 | baseline | 2 | ✅ | unknown |  | The answer says there is no Sponsored Products row for hour 3 on Nov 26, that mi |
| D17 | skill | 1 | ✅ | unknown |  | The answer says there is no row for hour 3, treats missing data as unknown rathe |
| D17 | skill | 2 | ✅ | unknown |  | The answer says the feed has no row for hour 3, treats the spend as unknown rath |
| D18 | baseline | 1 | ❌ | $474 |  | The answer gives the correct pre/post profit (-$767, -$294) and the 15.9% CM2, a |
| D18 | baseline | 2 | ❌ | $474 |  | The answer gives the correct profits (−$767 and −$294) and the 15.9% CM2, but it |
| D18 | skill | 1 | ✅ | +$474 |  | Profit figures and CM2% match within rounding, the answer notes Nov 22 is about  |
| D18 | skill | 2 | ✅ | +$474 |  | The answer gives pre/post ad profit of −$767.47 and −$293.63, a CM2% of 15.9%, s |
| D19 | baseline | 1 | ❌ | 1 keyword pause, 3 bid decreases, 1 nega |  | missing: ['2026-11-02 keyword_paused cheap measuring cups', '2026-11-09 bid_chan |
| D19 | baseline | 2 | ❌ | 5 changes |  | missing: ['2026-11-02 keyword_paused cheap measuring cups', '2026-11-09 bid_chan |
| D19 | skill | 1 | ❌ | 5 changes (1 keyword paused, 3 bid decre |  | missing: ['2026-11-02 keyword_paused cheap measuring cups', '2026-11-09 bid_chan |
| D19 | skill | 2 | ❌ | 5 changes |  | missing: ['2026-11-02 keyword_paused cheap measuring cups', '2026-11-09 bid_chan |
| D20 | baseline | 1 | ✅ | 57.6% |  | The answer computes NTB orders (771) divided by total attributed orders (1,339)  |
| D20 | baseline | 2 | ✅ | 57.6% |  | The answer computes the NTB share as new-to-brand orders (771) divided by total  |
| D20 | skill | 1 | ✅ | 57.6% |  | The answer states the formula as NTB orders ÷ attributed orders (771 ÷ 1,339 = 5 |
| D20 | skill | 2 | ✅ | 57.6% |  | The answer explicitly defines NTB share as NTB orders divided by attributed orde |
| D21 | baseline | 1 | ✅ | 55.42% |  | The answer divides total spend by total 7-day sales and warns against averaging  |
| D21 | baseline | 2 | ❌ | 55.4% |  | The answer clearly uses total spend ÷ total sales and rejects averaging the ACOS |
| D21 | skill | 1 | ✅ | 55.42% |  | The answer computes ACOS as total spend divided by total 7-day sales and explici |
| D21 | skill | 2 | ✅ | 55.4% |  | The answer divides total spend by total 7-day sales and says it did not average  |
| D22 | baseline | 1 | ❌ | $3142.97 |  | missing: ['Cutting Board'] |
| D22 | baseline | 2 | ❌ | $3142.97 |  | missing: ['Cutting Board'] |
| D22 | skill | 1 | ❌ | -$3,037.61 |  | missing: ['Cutting Board'] |
| D22 | skill | 2 | ❌ | Cutting Board ad group, -$3,037.61 ad pr |  | The answer states the ad profit formula and gives the correct figures (-$4,879.6 |
