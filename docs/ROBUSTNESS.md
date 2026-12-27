# How many account reviews earn their cost?

**Run a shadow pilot at five monthly slots. Record the sixth candidate separately.** Keep discount ranking as a challenger. The apparent winner changes with capacity, buyer mix and evidence rules. Do not book the measured differences as revenue.

## What changes at the margin?

These are five selection months from June to October 2011, with July to November outcomes for 20 products. The hand warmer is excluded. Pricing stops when eligible exceptions run out.

| Monthly limit | Reviews used | Measurable | Pricing gap | Discount gap at same limit | Pricing less discount |
|---:|---:|---:|---:|---:|---:|
| 2 | 10 | 5 | £354.35 | £501.45 | −£147.10 |
| 4 | 20 | 12 | £589.85 | £541.05 | £48.80 |
| 5 | 25 | 14 | £599.65 | £549.05 | £50.60 |
| 6 | 29 | 16 | £618.85 | £618.85 | £0 |
| 10 | 35 | 19 | £618.87 | £618.87 | £0 |
| 20 | 35 | 19 | £618.87 | £618.87 | £0 |

Discount uses all available slots. At ten, matching discount to the same 35 reviews still yields £618.87. At five, both rules picked the same 20 account-months worth £529.85. The five exclusive slots per rule yielded £69.80 for pricing versus £19.20 for discount. Only 14 pricing and 13 discount reviews had supported follow-up. Unmeasured outcomes remain unknown. All reviews consume analyst time.

## How fragile is £50.60?

- Monthly differences were −£9.20, +£24.80, £0, +£35 and £0. Leaving out June, July, August, September or October respectively leaves £59.80, £25.80, £50.60, £15.60 or £50.60. September and October supplied 87.8% of pricing pounds.
- Twelve unique accounts filled 25 pricing reviews. The largest contributed £336.75 (56.2%). Without replacement the remainder is £262.90. Separately, removing each of the 15 unique accounts selected by either rule across every month and refilling slots from frozen rankings gives a lead from −£9.20 to £69.80. Four removals leave no positive lead. Peer prices are held fixed in this ranking stress test.
- Across the existing eleven matched-volume scenarios pricing wins once, ties eight times and loses twice. An 84-day lookback favours discount by £144. A five-invoice minimum favours it by £32.38. These scenarios share data and change measurable opportunity. They are neither independent trials nor an out-of-sample validation.

## Break-even economics

Let the effective yield be the fraction of a historical gap converted to incremental contribution after commercial adjustments and volume effects, before review costs. This is an assumption. For a common yield and common unit review cost, incremental contribution equals **additional observed gap × yield − extra reviews × cost − switching costs**. Model a negative demand effect separately if it exceeds the recovered amount.

| Decision over five months | Extra reviews | Additional gap | Maximum cost per extra review at 25% yield | At 100% yield |
|---|---:|---:|---:|---:|
| Start at five vs no reviews | 25 | £599.65 | £6.00 | £23.99 |
| Five to six | 4 | £19.20 | £1.20 | £4.80 |
| Six to ten | 6 | £0.02 | <£0.01 | <£0.01 |
| Five to ten directly | 10 | £19.22 | £0.48 | £1.92 |
| Ten to twenty | 0 | £0 | Undefined | Undefined |

These alternatives overlap. Compare one change at a time using unrounded amounts. For example, at an illustrative 25% yield and £5 per review, starting at five leaves £24.91, while moving from five to six loses £15.20. Switching 25 slots from discount to pricing creates £12.65 of headroom at the same yield before any extra implementation cost. The £5 cost and 25% yield are examples only. No intervention was observed.

Before scaling, freeze both rankings on new months, log review minutes, approvals and reasons for rejection, and compare realized contribution and repeat orders with a randomized holdout where feasible. Evaluate incremental slots separately. If the measured contribution fails to cover costs, keep the smaller queue or stop.

## Reproduction

Run `python robustness.py` after the [performance build](BACKTESTING.md). It checks the latest local manifests, replays the rankings for limits 1–10 and 20, and reconciles every deterministic monthly and pooled result at 5, 10 and 20 to saved runs. The local aggregate file is `outputs/robustness/analysis.json`. The [management dashboard](../powerbi/README.md) uses the same calculations.
