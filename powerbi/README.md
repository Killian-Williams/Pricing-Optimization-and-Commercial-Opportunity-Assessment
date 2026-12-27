# Pricing management dashboard

Open [Management.html](Management.html) in a browser for an immediate interactive view. Choose the monthly limit for the queue. The stress test stays at five and each economic comparison uses its stated limits.

## Power BI Desktop

1. Keep [Pricing.pbip](Pricing.pbip), Pricing.Report and Pricing.SemanticModel together. For a separate copy, extract the package to a short local folder outside cloud sync.
2. Open Pricing.pbip with a Desktop build supporting Power BI projects and enhanced PBIR. If needed, enable those project features in Desktop options and restart. Select **Home → Refresh** on first open to populate the embedded Power Query tables. No local workbook paths or account identifiers are in the model.
3. Confirm the initial queue shows £599.65, 82.4% capture, £50.60 ahead of discount and 56% measurable. Select a month to inspect its outcomes. Clear the selection to restore pooled results.

| Page | Management question | Interpretation |
|---|---|---|
| Review queue | What did five slots identify? | Each selection month uses next-month outcomes. Pricing, discount and revenue rank the same eligible pool. |
| Capacity | What does another slot add? | The cap is a maximum per month. Workload shows pricing reviews used over five months. Pricing stops when exceptions run out. |
| Robustness | Can the advantage disappear? | Compare matched-volume rules on the left. The right chart omits one month at a time at five slots. Positive differences favour pricing. |
| Economics | What contribution might cover review costs? | Select one yield and one cost. The cards display active assumptions. Defaults of 25% and £5 are illustrations. |

“Start five” compares with no reviews. “Switch from discount” holds five slots fixed. “Expand to ten” starts at five and “Expand to twenty” starts at ten. The remaining rows split five to ten into two steps. Never sum the alternatives. No additional reviews means no per-review ceiling. No selling price changes or realized gains were observed as part of this test.

## Data and maintenance

The seven tables are intentionally independent. Cycles contains five selection months at five slots. Limits contains eleven pooled caps. Rules and Exclusions hold separate stress tests. Choices holds six decisions. Realisation and UnitCost supply selectable assumptions to DAX. This keeps overlapping scenarios out of combined totals. The [commercial analysis](../docs/ROBUSTNESS.md) covers the evidence and caveats.

Desktop refresh reloads the embedded snapshot. To replace it, rebuild the [backtest](../docs/BACKTESTING.md), then run `python robustness.py` and `python build_dashboard.py` at the repository root. Check the narrative against new results before release. The generator rewrites the supplied pages, model and HTML. Preserve separate copies of any manual edits. Run `python -m unittest discover -s tests -v` to check snapshot agreement, measures referenced by visuals and page bounds.

The project files passed Microsoft JSON schema validation and the model loaded in Microsoft’s Tabular Object Model. Power BI Desktop rendering and DAX execution await a Desktop smoke test. At the example settings, starting five should show £24.91 and five to six should show −£15.20. With 100% yield and £0 cost these become £599.65 and £19.20.

Data derived from Daqing Chen, [Online Retail II](https://doi.org/10.24432/C5CG6D), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [Microsoft’s project guide](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) and [report format documentation](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report).
