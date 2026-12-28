# Excel scenario model

Choose **Base**, **Downside** or **Upside** in Summary C3. Change the blue assumption cells to test a different case. The four worksheets separate decisions, drivers, calculations and [aggregate evidence](../evidence/finance.json). All assumptions below are illustrative. No elasticities or costs were estimated from the sales records.

| Driver | Base | Downside | Upside |
|---|---:|---:|---:|
| Share of £0.25 price difference applied | 60% | 20% | 100% |
| Volume response | −5% | −15% | 0% |
| Variable cost per unit | £1.00 | £1.25 | £0.85 |
| Review cost per account | £5 | £10 | £2 |
| Portfolio yield before review costs | 25% | 0% | 50% |

## Product economics

For the 108 units in 17 invoices, multiply the revised unit margin by expected units, deduct one account review and subtract the original contribution. The Base case changes the unit price from £1.85 to £2.00 and produces 102.6 expected units. Sales rise £5.40 and contribution rises £5.80 after review. The smaller volume also reduces variable cost. At least 97 whole units are needed to preserve contribution. A nonpositive proposed unit margin leaves this threshold undefined.

If the [discount was authorized](PHASE_1_INVESTIGATION.md), retain existing terms. Zero recovery and zero volume change isolate the cost of checking the account. The cost of taking no action is zero by assumption.

## Review capacity

The [20-product study](ROBUSTNESS.md) uses five selection months. Multiply the difference in measured gaps by the assumed yield, then deduct the change in reviews times the review cost. Switching costs are excluded. Compare each alternative separately. The SKU and portfolio decisions cover different populations and periods.

## Rebuild and verify

The repository excludes Excel files under its publication controls. The model uses only public aggregates and has no external data connection. In an environment with Node and `@oai/artifact-tool` available, run these commands from the repository root.

```powershell
node build_finance.mjs
./verify_finance.ps1
```

The builder writes `outputs/pricing-22632/Pricing-scenarios.xlsx`. The optional Windows verification uses Excel to test the saved workbook in memory and closes it without saving changes. For a refreshed dataset, run `python finance_inputs.py` after the [full backtest](REPRODUCE.md), review any change in scope and update the accompanying scenario examples and tests.
