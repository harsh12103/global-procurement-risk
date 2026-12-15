# Rebuild the report in Power BI Desktop
This is a build guide, not a PBIX. The published interactive dashboard runs as HTML.
1. Import `bi_metrics.csv` as **Metrics**, and `exposure_assumptions.csv` as **Assumptions**. In Power Query, convert `month` to Date by parsing the ISO text after appending `-01` (for example, `Date.FromText([month] & "-01", [Format = "yyyy-MM-dd"])`). Set prices and percentages to decimal number, budget to whole number.
2. Create a one-to-many relationship from Assumptions[commodity] to Metrics[commodity]; filter single direction. Add a single-select Metrics[month] slicer and Assumptions[category] slicer. Add a What-if numeric range parameter from 0 to 1 at 0.05 increments (default 1) for the scenario multiplier.
3. Use the following measures (name the What-if table and column **Scenario Multiplier**). With no single month selected, the exposure cards intentionally return blank so the report doesn't add multiple monthly sensitivity snapshots.

```dax
Monthly Impact USD =
IF(
    HASONEVALUE(Metrics[month]),
    SUMX(
        Metrics,
        DIVIDE(RELATED(Assumptions[annual_spend_usd]), 12) *
        RELATED(Assumptions[pass_through]) *
        DIVIDE(Metrics[variance_pct], 100) *
        SELECTEDVALUE('Scenario Multiplier'[Scenario Multiplier], 1)
    )
)

Upward Exposure USD =
IF(
    HASONEVALUE(Metrics[month]),
    SUMX(VALUES(Assumptions[commodity]), MAX(0, [Monthly Impact USD]))
)

Contracts to Review =
IF(
    HASONEVALUE(Metrics[month]),
    COUNTROWS(FILTER(VALUES(Assumptions[commodity]), [Monthly Impact USD] >= 10000)) + 0
)
```
4. Add cards for net exposure, upward exposure, and contracts to review. Add a bar chart by commodity (Monthly Impact USD) and a matrix sorted by Monthly Impact USD. Format the already-scaled variance fields as decimal numbers with a % display suffix, not Power BI's percentage scaling.
5. For the trend, add a second page with a commodity slicer and a line chart of month, price and baseline, using a single commodity and date range so unlike units are never mixed.
6. Reconcile November 2026 at the 1.00 setting: Europe natural gas about $97,536 upward/month; Brent about $10,127 upward/month. Two commodities cross the $10k illustrative review threshold; both checks come from the same testable SQL and CSV data.
