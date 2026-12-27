# Phase 1 commercial investigation

**Decision** — Should Sales review any discounts on the Red Retrospot Hand Warmer (22632)? Identify which orders warrant a terms check and what evidence Finance can use in Phase 2. A decision to leave prices unchanged is a valid outcome.

The roadmap allocates 3–5 hours. The five tasks below total 4 hours, leaving up to an hour for reconciliation issues. Track completion in [the checklist](todo.md).

## What makes the decision worth testing

The [published product totals](../evidence/hand_warmer.json) allow a simple cross-check before attributing any difference to pricing. The £2.10 comparison uses the median in each smaller band.

| UK order size | Purchases | Supported | Units | Sales | Difference from £2.10 × units |
|---|---:|---:|---:|---:|---:|
| 1–11 | 267 | 251 | 931 | £1,931.10 | £24.00 |
| 12–24 | 131 | 117 | 1,860 | £3,900.00 | £6.00 |
| Combined | 398 | 368 | 2,791 | £5,831.10 | £30.00 |

That £30 is about 0.51% of smaller-order sales. With only £1.85 and £2.10 observed, it represents 120 units at the lower price. It assumes unchanged quantities and says nothing about entitlement to a discount. Start with the 1–11 band because it accounts for £24 of the £30. Check whether the lower prices had enough peer history, coincided with a market price change or recurred for the same buyer.

The other 20 purchases generated £6,259.80 and had no supported comparison. Sales should examine the terms behind the nine 49+ purchases separately. The [wider account study](../docs/COMMERCIAL_REVIEW.md) excluded this product. Keep its amounts and review capacity out of the SKU calculation.

## Evidence and method

- Use the existing UK invoice-product calibration extract for September 2010 through May 2011. Reconcile against [product_case.py](../product_case.py) and the frozen JSON before interpreting any detail. Refresh missing inputs using [the technical guide](../docs/TECHNICAL_GUIDE.md) only during implementation.
- Retain the existing 56-day prior window, same band, other customers, earlier dates only, minimum ten invoices and three peers. Use the exported reference and the existing repricing and classification functions. The monthly exception runner explicitly excludes 22632.
- Calculate the historical gap as positive reference minus actual price times quantity for rows classified below reference. Keep unsupported amounts unknown. Separate possible repricing and disclose missing 14-day or 42-day comparisons. Use decimal arithmetic and round totals to pennies.
- Keep transaction detail and diagnostic tables in ignored local paths. Publish only aggregate findings without identifiers or buyer histories. Leave generated reports and frozen evidence unchanged.

## Work sequence

1. Reconcile the pilot population.
2. Explain the £30 comparison using peer evidence.
3. Checkpoint A verifies the population and price classifications.
4. Investigate buyer concentration and recurrence (task 3) and bulk exposure (task 4). Task 4 needs only the reconciled population.
5. Write the decision brief and Phase 2 inputs (task 5), then complete checkpoint B.

## Decision rules and limitations

| Evidence | Commercial response |
|---|---|
| Supported below-reference purchase | Check contract, promotion and invoice terms before considering action. Show how much remains if the largest buyer is removed. |
| No qualifying purchases | Record zero qualifying cases and recommend no targeted corrections. Keep unsupported exposure visible. |
| Possible repricing or thin history | Route to manual investigation. A missing comparison period limits confidence in price stability. |
| Large-volume concentration | Ask Sales to verify negotiated tiers and repeat commitments before any change. |

The transaction history cannot establish elasticity, lost orders, discount authorization or margin. Record who can resolve each unknown. Finance needs unit cost and review cost, Sales needs terms and a demand test would be needed to estimate buyer response. Keep scenario assumptions separate from historical observations. Excel modelling, portfolio backtesting, Power BI and publication belong to later phases.
