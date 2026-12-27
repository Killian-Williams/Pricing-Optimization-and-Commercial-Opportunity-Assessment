# Phase 1 checklist

Use the [commercial plan](plan.md) for definitions. Run commands from the repository root with the project Python environment. All five implementation tasks are complete. Owner reviews remain open. Each task includes its own verification time.

## 1. Reconcile the pilot population

**40 min · Small · No dependencies**
Files — `commercial_investigation.py`, `tests/test_commercial_investigation.py`

Read the existing `outputs/segmentation/band_peer_detail_v3.csv` locally and validate the population before grouping sales.

**Acceptance**
- [x] Confirm UK SKU 22632, September 2010 through May 2011, unique invoice-product keys, positive quantities and valid bands.
- [x] Match 418 purchases, 6,119 units, £12,090.90 and 368 supported purchases. Match every band and price subtotal in the frozen JSON.

**Verification**
- [x] Run `python product_case.py` and compare with `evidence/hand_warmer.json`. Run `python -m unittest discover -s tests -p test_commercial_investigation.py -v` including duplicate and mismatched-total fixtures.

## 2. Explain the smaller-order price difference

**60 min · Medium · Requires 1**
Files — `commercial_investigation.py`, `tests/test_commercial_investigation.py`, `outputs/commercial/price_bridge.csv`

Trace the £1.85 units through the peer rules using `repricing_note`, `amounts` and `classify`. Show the flat-price comparison beside the actual peer gap.

**Acceptance**
- [x] Reconcile 398 purchases, 30 unsupported, 120 lower-price units and the £24 plus £6 differences by band.
- [x] Allocate the flat-price difference once across unsupported, possible repricing, consistent, above and below reference. Report the peer gap separately and explain any difference.
- [x] Flag missing comparison periods within each supported category without double counting.

**Verification**
- [x] Run `python commercial_investigation.py` and the focused tests from task 1. Check boundary cases at 9 versus 10 invoices and 2 versus 3 peers, changed medians and a missing reference.

## Checkpoint A — Evidence review

- [x] Confirm both price and quantity summaries tie to the same population. Inspect one example per populated status locally. Resolve discrepancies before interpreting results.
- [ ] Review the reconciliation and classification rules with the project owner.

## 3. Test whether discounts recur

**50 min · Medium · Requires 2**
Files — `commercial_investigation.py`, `tests/test_commercial_investigation.py`, `outputs/commercial/recurrence.csv`

Distinguish repeated discounts from a one-off order or a single busy month.

**Acceptance**
- [x] Report distinct buyers and months for qualifying gaps. Count buyers with a gap on two or more distinct dates and show subsequent same-band purchases at £2.10 where observed.
- [x] Show the largest buyer’s share of qualifying pounds and the amount left without that buyer. Show unavailable shares when the denominator is zero.
- [x] Distinguish no observed later order from a later purchase without a gap. Disclose the May cutoff and unequal follow-up time.

**Verification**
- [x] Rerun task 1 tests and the script. Check same-day orders, a later full-price purchase and an empty qualifying set. Reconcile monthly and buyer totals to task 2.

## 4. Assess exposure to bulk terms

**35 min · Medium · Requires 1**
Files — `commercial_investigation.py`, `tests/test_commercial_investigation.py`, `outputs/commercial/bulk.csv`

Measure dependence on large purchases and identify what Sales must verify.

**Acceptance**
- [x] Separate 25–48 from 49+ purchases. Reconcile 20 purchases, 3,328 units, £6,259.80 and zero supported comparisons.
- [x] Report distinct buyer counts, repeat purchasing and largest buyer revenue share per band. Keep peer gaps unknown and list the terms needed to assess volume pricing.

**Verification**
- [x] Rerun the script and focused tests. Check quantities 24, 25, 48 and 49. Independently confirm nine 49+ purchases at £1.85 generated £5,305.80.

## 5. Prepare the commercial decision brief

**55 min · Small · Requires 2, 3 and 4**
Files — `docs/PHASE_1_INVESTIGATION.md`, `outputs/commercial/scenario_inputs.csv`

Recommend which terms Sales should check first and define the historical inputs available to Finance.

**Acceptance**
- [x] State the recommended action, qualifying purchases and pounds, concentration, evidence limitations and what would change the decision.
- [x] Supply aggregate inputs with metric, band, period, units, value, source and observed or assumed status. Leave unknown costs, recovery rates and volume response blank with named owners.
- [x] Keep bulk sales, the £30 comparison and peer gaps separate. Exclude portfolio results from model inputs and avoid claims of realized gains.

**Verification**
- [x] Regenerate outputs twice and compare totals. Trace every quoted amount to a table and check that no customer or invoice identifiers appear in the brief or handoff.

## Checkpoint B — Ready for Phase 2

- [x] Run `python -m unittest discover -s tests -v`, `python -m unittest -v test_pricing_engine` and `python build_review.py --check`. Record any missing prerequisites or failures.
- [x] Check `git status --short` and `git diff --check`. Verify private outputs remain ignored and published evidence is unchanged.
- [ ] Review the recommendation and outstanding Sales and Finance assumptions with the project owner before modelling.

## Verification record

All 418 peer windows matched. The seven investigation tests passed as part of 22 discovery tests. Seven additional pricing-engine tests passed. The publication check passed and two runs produced identical hashes for the four local CSVs. See [the decision brief](../docs/PHASE_1_INVESTIGATION.md) for the findings and unresolved assumptions.
