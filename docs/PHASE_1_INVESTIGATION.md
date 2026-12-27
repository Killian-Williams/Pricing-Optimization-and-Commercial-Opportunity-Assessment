# One account explains the entire £27 price gap

**Decision for Sales · UK Red Retrospot Hand Warmer (22632) · September 2010 to May 2011**

Keep prices unchanged. Check whether one account had permission to combine deliveries for a volume discount. All 17 qualifying invoices belonged to that account over two consecutive days. Before spending time on individual invoices, look for a common purchase order, shipment arrangement, promotion or customer price agreement. Close the case if the terms explain the price. If they do not, check whether the same pricing rule still applies on recent orders.

## Which differences warrant review?

The [published pilot](../evidence/hand_warmer.json) reconciles to 418 purchases, 6,119 units and £12,090.90. Of those, 398 purchases of at most 24 units generated £5,831.10. Charging £2.10 for all 2,791 units at unchanged volume would have added £30. The peer comparison supports £27 of that difference, or 0.46% of smaller-order sales.

| Units per invoice | Supported / total | Units at £1.85 | Flat difference | Below-reference invoices | Supported gap |
|---|---:|---:|---:|---:|---:|
| 1–11 | 251 / 267 | 96 | £24.00 | 16 | £24.00 |
| 12–24 | 117 / 131 | 24 | £6.00 | 1 | £3.00 |
| Total | 368 / 398 | 120 | £30.00 | 17 | £27.00 |

One 12-unit purchase had nine peer invoices from nine buyers, one invoice short of the threshold. Its £3 difference remains unverified. Of the 368 supported purchases, 351 matched the reference. All 17 exceptions had a £2.10 median in both comparison periods. No supported purchase signalled a median change or exceeded its reference. For 48 matching purchases, one comparison period was empty, so stability could not be assessed.

## Does the pattern persist?

| Purchase date | Flagged / all small purchases | Flagged units | Sales at £1.85 | Gap at £0.25 per unit |
|---|---:|---:|---:|---:|
| 1 December 2010 | 5 / 14 | 30 | £55.50 | £7.50 |
| 2 December 2010 | 12 / 19 | 78 | £144.30 | £19.50 |
| Total | 17 / 33 | 108 | £199.80 | £27.00 |

The buyer returned on the second date at the same discounted price. No later purchase of this SKU by that account was observed through 31 May 2011. There was no observed return to £2.10 and no evidence of recurrence across months. Follow-up time varies with purchase date. The workbook sheets overlap on these dates. The cleaning step retained only the newer sheet's invoices, and both sheets recorded the same discounted unit totals on each date.

**Two checks reduce the gap to £0.** Removing the largest buyer eliminates 100% of the gap. Separately, excluding invoices when the buyer purchased more than 24 units of this SKU that day removes both dates. Daily totals of 30 and 78 units fall in bands without supported benchmarks. This sensitivity tests the effect of invoice splitting. Only the terms can establish whether purchases qualify together.

## Where is revenue concentrated?

| Units | Purchases | Buyers | Buyers on multiple dates | Units sold | Sales | Largest buyer share |
|---|---:|---:|---:|---:|---:|---:|
| 25–48 | 11 | 10 | 1 | 460 | £954.00 | 15.85% |
| 49+ | 9 | 8 | 1 | 2,868 | £5,305.80 | 69.87% |

None of these 20 purchases had sufficient peers. Treat £6,259.80 as sales exposure. The 25–48 band had one discounted order of 48 units and ten at £2.10. All nine larger purchases were at £1.85. A single 2,004-unit order accounted for £3,707.40, or 30.7% of all pilot sales. Verify minimum quantities, rebates and repeat commitments on that agreement before considering a bulk price change.

## Finance handoff

Use the 108 flagged units and £199.80 of sales as the historical scenario base. Leave the price unchanged in the baseline. At fixed volume the full £0.25 correction would yield £27 before review costs. Losing 13 of the 108 units at £2.10 would reduce sales to £199.50, below the original amount. That is a revenue sensitivity only. Profit depends on unit cost and the cost of review.

- **Sales** should confirm eligibility and the recoverable fraction. A valid agreement removes the case from consideration.
- **Finance** should supply variable unit cost and the cost of reviewing one account. Count the review once across all 17 invoices.
- **Commercial Analytics** should test volume response using current evidence. These records contain completed purchases only. They cannot establish lost demand or buyer response to a higher price.

Keep the £30 and £27 as alternative comparisons. Do not add them, annualise this two-day event or combine it with the [separate portfolio backtest](BACKTESTING.md).

## Reproduce the analysis

After [calibration](TECHNICAL_GUIDE.md), run `python commercial_investigation.py` from the repository root. The script checks the frozen totals, then independently reconstructs the preceding 56 days of UK peers for each invoice, excluding the same day and buyer. It requires ten invoices and three other buyers in the same quantity band. It compares the last 14 days with the earlier 42 days using the existing classification rules.

Local files in `outputs/commercial/` include `price_bridge.csv` for the first table, `recurrence.csv` for distinct buyers and dates, `bulk.csv` for concentration and `scenario_inputs.csv` for Excel. The recurrence total counts each buyer once. Daily rows overlap by buyer. Blank peer gaps mean insufficient evidence. Blank assumptions await input from the listed owner. The [source workbook](REPRODUCE.md) and local diagnostics stay outside Git.
