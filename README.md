# Global Procurement Risk Monitor

**Decision:** Which supplier contracts should a multinational manufacturer review first when global commodity benchmarks move?

This portfolio case study models the buying team's monthly exposure across Brent crude, European natural gas, aluminum, copper, zinc and tin. It uses observed market prices and a clearly labelled **illustrative** purchasing budget. No company data, realized savings or contract decisions are claimed.

**Try it:** Open [the dashboard](https://harsh12103.github.io/global-procurement-risk/) or [download this repo](https://github.com/harsh12103/global-procurement-risk/archive/refs/heads/main.zip), unzip it and open `index.html` in any modern browser. It runs offline with no API keys.

## What the dashboard solves

A large price swing is not always the largest budget risk. The dashboard combines benchmark movements with illustrative spend and pass-through assumptions, then ranks inputs by estimated monthly cost impact. The decision brief updates with the month, category and scenario.

## Power BI Desktop project

[Download the native Power BI project](Procurement-Power-BI.zip). Extract the entire archive, open the `.pbip` in Windows Power BI Desktop, and use Home → Refresh if values are not yet loaded. The archive contains the report visuals, DAX measures and a semantic model with embedded data. The source files were checked outside Desktop; rendering in Desktop was not verified. This download is PBIP, not PBIX.

## Business finding: November 2026

At the default scenario, European natural gas was **69.7% above its prior 12-month average**. It accounted for **$97.5k of $111.7k modelled monthly upward exposure** (about 87%). Brent crude was a distant second at **$10.1k**. Both exceeded the example $10k review threshold.

**Recommended action:** Start with natural gas. Confirm contract reset dates, actual unhedged volumes, regional benchmark linkage, and supplier pass-through clauses. Request updated supplier quotes before changing purchasing terms. Separately, check whether aluminum suppliers are passing benchmark declines through to quotes. The dollar estimates are sensitivities, not amounts the company actually paid or saved.

## KPIs

- **Upward exposure:** Sum of positive modelled monthly impacts; it does not net away risk on one input with declines on another.
- **Net exposure:** Signed sum after offsets.
- **Contracts to review:** Count of inputs with at least a $10k modelled monthly increase. One illustrative contract per input.
- **Largest increase:** Input with the highest positive modelled monthly impact.

![Dashboard KPI cards](kpi-preview.png)

## Charts and review queue

1. **Benchmark trend** shows up to 24 months for one input. The dashed line uses the preceding 12 months, excluding the selected observation; no future observations enter the baseline.

   ![Benchmark trend chart](trend-preview.png)

2. **Exposure by input** compares signed USD sensitivities, not the raw prices of commodities with different units. The scenario slider scales assumed pass-through across all contracts.

   ![Exposure ranking chart](exposure-preview.png)

3. **Contract review queue** shows price/unit, trailing-12-month variance, year-on-year change, monthly impact and a suggested action. The month and category controls filter both the queue and the KPIs.

## Full dashboard

![Global Procurement Risk Monitor screenshot](dashboard-preview.png)

## Data and methods

- **858 monthly benchmark observations × 4 columns** (January 2015–November 2026; 6 benchmark series). The first 12 months supply baseline history, so the dashboard has **786 scored observations** (January 2016–November 2026).
- **Python:** Read the original Excel workbook, normalize the selected series to one row per input and month, and reject missing, nonpositive or duplicate values. Reconcile every SQL variance against an independent calculation.
- **SQLite:** Use `LAG()` for year-over-year change and an explicit `ROWS BETWEEN 12 PRECEDING AND 1 PRECEDING` frame for the baseline. The ingestion checks guarantee contiguous months before these window functions run.
- **Monthly impact:** `annual spend / 12 × (benchmark price / trailing mean − 1) × contract pass-through × scenario multiplier`.
- **Power BI:** [Build guide and DAX](Power-BI-build.md), with CSV inputs ready for import. The live dashboard is browser-based; no PBIX is included.

### Limitations and source

The benchmark workbook uses nominal USD and varying units. Benchmark movements are not supplier prices. The simple sensitivity model assumes steady spend and linear pass-through; it excludes freight, FX, supplier premiums, volume changes and hedging. A business user should replace assumptions with actual contract data before using the ranks.

Source: **The World Bank: World Bank Commodity Price Data (The Pink Sheet): World Bank Prospects Group and series providers documented in the workbook.** [Workbook and metadata](https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/world-bank-commodities-price-data-the-pink-sheet) · [Dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets). December 2, 2026 workbook. Selected benchmark series were reshaped and derived metrics calculated; no source endorsement is implied.

## Project structure

```text
global-procurement-risk/
├── index.html                # Interactive dashboard; open directly or use GitHub Pages
├── dashboard.template.html   # Dashboard source template
├── build.py                   # Python validation, SQL execution, HTML/CSV export
├── metrics.sql                # Reusable SQL window calculations
├── benchmark_prices.csv       # Cleaned benchmark inputs
├── bi_metrics.csv             # SQL output ready for Power BI or Excel
├── exposure_assumptions.csv   # Illustrative budgets and pass-through assumptions
├── Power-BI-build.md           # Modeling, DAX and report layout guide
├── smoke_test.py               # Browser interaction and output checks
├── *-preview.png               # Dashboard and component screenshots
└── requirements.txt
```

### Reproduce

Download the historical monthly Excel workbook from the [source page](https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/world-bank-commodities-price-data-the-pink-sheet). The build pins the date range; newer releases may revise historical prices.

```bash
pip install -r requirements.txt
python build.py /path/to/CMO-Historical-Data-Monthly.xlsx
pip install playwright
playwright install chromium
python smoke_test.py
```
