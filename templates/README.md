# Retail pricing and account review

**Where is the business potentially losing revenue through inconsistent pricing, and which pricing opportunities should management prioritise for investigation?**

**Keep the hand warmer price unchanged while Sales checks one buyer’s volume terms. Test five account reviews per month across the wider portfolio.** These decisions draw on separate UK samples from [Online Retail II](https://doi.org/10.24432/C5CG6D).

[Executive brief (PDF)](docs/Executive-brief.pdf) · [Excel scenarios](docs/FINANCE.md) · [Power BI project](powerbi/README.md) · [Reproduction guide](docs/REPRODUCE.md)

| Commercial question | Evidence | Recommended action |
|---|---|---|
| Did small orders receive an unexplained discount? | [One buyer](docs/PHASE_1_INVESTIGATION.md) accounted for all £27 across 17 invoices on two days. | Check the purchase agreement and delivery schedule. |
| Would a higher price protect contribution? | The [illustrative Base case](docs/FINANCE.md) needs 97 units at £2.00 to cover one £5 review at £1 variable cost. | Verify costs and test demand before changing terms. |
| How valuable is another review? | [Four extra reviews](docs/ROBUSTNESS.md) identified £19.20 more historical gap across five months. | Record the sixth candidate separately and measure actual costs. |

To explore capacity without Power BI Desktop, download [the standalone dashboard](powerbi/Management.html) and open it locally in a browser. The dashboard covers 20 products and excludes the hand warmer.

## Red Retrospot Hand Warmer · SKU 22632

From September 2010 through May 2011, UK buyers ordered **$units hand warmers** across **$pilot_total purchases**, generating **$revenue** in sales. Revenue is the sum of each purchase’s unit price multiplied by its quantity. It excludes other products on the invoice.

Although 88% of purchases met the benchmark requirements, these transactions represented only 44.4% of product revenue. In a real scenario, management should therefore combine automated pricing reviews for smaller purchases with manual assessment of high-value wholesale agreements.

![At $bulk_price, $low_orders purchases accounted for $low_volume of units and $low_sales in revenue.](docs/figures/price-mix.svg)

Orders averaged **$low_mean units at $bulk_price** and **$high_mean units at $regular_price**. Large buyers may have qualified for volume discounts. These observations cannot tell us whether offering the lower price to smaller buyers would increase their orders.

![Orders of 49 or more units generated the most revenue at $large_sales, with a median unit price of $bulk_price.](docs/figures/order-revenue.svg)

Just **$large_orders orders of 49 units or more** generated **$large_sales ($large_share of revenue)**. All of them sold at $bulk_price. Before changing the bulk price, review those terms with Sales and assess how a change could affect repeat orders.

## Findings and recommendation

**Check whether the invoices drew on one volume agreement.** One buyer ordered 30 units on 1 December 2010 and 78 on 2 December. Excluding purchases where daily volume exceeded 24 units removes the entire £27 supported gap. The invoice history cannot establish whether the buyer qualified for combined pricing.

![Hand warmer benchmark coverage by order size. $pilot_supported of $pilot_total purchases had enough peer history. Neither band above 24 units had a supported comparison.](docs/figures/hand-warmer.svg)

The pilot covered $pilot_supported of $pilot_total purchases ($pilot_share) through May 2011. Orders of 49 or more units had a lower median price of $bulk_price, but none of the $bulk_total purchases above 24 units met the evidence threshold. Keep those orders under manual review. A lower bulk price alone cannot establish underpricing.

## Methodology

1. **Reconcile transactions.** DuckDB checks overlapping worksheets, excludes cancellations and invalid sales, and combines lines for each invoice and product.
2. **Compare like orders.** For each purchase, calculate the median unit price paid by other UK customers for the same product and quantity band over the previous 56 days. Exclude the purchase date and the buyer.
3. **Check the evidence.** Require at least ten peer invoices and three other customers. Leave the benchmark blank when support is insufficient. Flag a potential market price change when the recent 14-day median differs from the preceding 42-day median.

[Hand warmer data](evidence/hand_warmer.json) · [Quantity bands](config/ProductBands.csv) · [Technical guide](docs/TECHNICAL_GUIDE.md)

## Separate validation across 20 other products

The [account-selection backtest](docs/BACKTESTING.md) excluded SKU 22632. It tested how Sales could allocate limited review time across other products. Each selection from June through October 2011 was evaluated against the following month’s purchases.

With five reviews per month, pricing exceptions identified **$small of $total** in measurable next-month gaps ($smallrate). That was $advantage more than the largest-discount strategy. At $n reviews each, the two strategies tied at $gap. These amounts describe historical gaps across the wider study and do not estimate revenue gains for the hand warmer.

The £50.60 lead at five slots disappears or reverses in four of 15 account-removal tests. Keep discount ranking as a challenger. The [robustness study](docs/ROBUSTNESS.md) explains how the next buyer fills a vacated slot.

<details>
<summary>View strategy and workload comparisons</summary>

![Four strategies compared at five reviews per month across 20 other products.](docs/figures/strategies.svg)

![Average gap per review at a ten-review monthly limit across 20 other products.](docs/figures/workload.svg)

Only $measured of $n baseline pricing reviews had measurable follow-up. Read the [commercial assessment](docs/COMMERCIAL_REVIEW.md) for limitations and the proposed pilot.

</details>

## Quick start

Use Python 3.12 and Git. The following commands run in PowerShell.

```powershell
git clone https://github.com/Killian-Williams/Pricing-Optimization-Commercial-Opportunity-Assessment.git
cd Pricing-Optimization-Commercial-Opportunity-Assessment
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe fetch_data.py
.\.venv\Scripts\python.exe reproduce.py
```

The full build downloads the workbook locally and rebuilds the database and reports. See the [reproduction guide](docs/REPRODUCE.md) for macOS, Linux and existing workbooks. To verify the published pages and figures without downloading records, run `python build_review.py --check` from the repository root.

## Commands

Use the project environment for commands that read the local database or run integration tests.

| Command | Purpose |
| --- | --- |
| `python product_case.py` | Print aggregate hand warmer results after calibration |
| `python build_review.py` | Rebuild the README, commercial review and figures from public aggregates |
| `python build_review.py --check` | Detect outdated pages and charts |
| `python -m unittest discover -s tests -v` | Test imports, backtesting, reporting and publication controls after a full build |
| `python -m unittest -v test_pricing_engine` | Check workbook reconciliation and pricing rules |

### Commercial analysis after the full build

| Command | Purpose |
| --- | --- |
| `python commercial_investigation.py` | Reconcile the pilot and export local review tables |
| `python robustness.py` | Replay workload limits and test account concentration |
| `python finance_inputs.py` | Rebuild the public scenario inputs after checking the study scope |
| `python build_dashboard.py` | Refresh the Power BI project and browser dashboard |

The [Excel guide](docs/FINANCE.md) describes the model builder and native Excel verification. The executive brief can be rebuilt with `python build_executive.py` using ReportLab 4.4.9. Review all scenario assumptions before publishing a refresh.

## Architecture

| Location | Responsibility |
| --- | --- |
| [config](config/) | Product selection, quantity bands and benchmark thresholds |
| [sql](sql/) | Transaction cleaning, peer comparisons and independent verification |
| [src](src/) | Python pricing logic, account selection and simulation |
| [evidence](evidence/) | Public aggregates for the pilot and the separate backtest |
| [templates](templates/) | Editable source for generated Markdown reports |

[Decision record](docs/decisions/001-pilot-scope.md) · [Report maintenance](docs/REFRESH.md) · [Tests](tests/)

## Contributing

Edit [the README template](templates/README.md) and regenerate the published files. Include the checks you ran and explain any changes to product scope or benchmark rules in your pull request. Keep workbooks, transaction extracts, customer identifiers and generated account lists out of Git.
