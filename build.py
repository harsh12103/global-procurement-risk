"""Build the offline dashboard and analytics tables from the World Bank workbook."""
import argparse
import csv
import json
from pathlib import Path
import re
import sqlite3
import openpyxl

ROOT = Path(__file__).resolve().parent
SOURCE = {
    "Crude oil, Brent": "Crude oil", "Natural gas, Europe": "Natural gas",
    "Aluminum": "Aluminum", "Copper": "Copper", "Zinc": "Zinc", "Tin": "Tin",
}

def build(workbook):
    wb = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
    rows = wb["Monthly Prices"].values
    metadata = [next(rows) for _ in range(6)]
    columns = {value.strip(): i for i, value in enumerate(metadata[4]) if isinstance(value, str)}
    records = []
    for row in rows:
        if not re.fullmatch(r"\d{4}M(0[1-9]|1[0-2])", str(row[0])) or not "2015M01" <= row[0] <= "2026M11":
            continue
        month = row[0].replace("M", "-")
        for label, commodity in SOURCE.items():
            idx = columns[label]
            price = row[idx]
            if not isinstance(price, (float, int)) or price <= 0:
                raise ValueError(f"Invalid/missing price: {month}, {label}: {price!r}")
            records.append((month, commodity, metadata[5][idx].strip("()").replace("$", "USD"), price))
    wb.close()
    expected = {(f"{y:04}-{m:02}", c) for y in range(2015, 2027) for m in range(1, 13) if (y, m) <= (2026, 11) for c in SOURCE.values()}
    assert len(records) == len(expected) and {(m, c) for m, c, _, _ in records} == expected, "Duplicate or missing commodity-month"
    with (ROOT / "benchmark_prices.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["month", "commodity", "unit", "price"])
        writer.writerows(records)
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.execute("CREATE TABLE prices(month TEXT, commodity TEXT, unit TEXT, price REAL, PRIMARY KEY(month, commodity))")
        db.executemany("INSERT INTO prices VALUES (?, ?, ?, ?)", records)
        metrics = [dict(r) for r in db.execute((ROOT / "metrics.sql").read_text())]
    assert len(metrics) == len(records)-72 and metrics[0]["month"] == "2016-01"
    assert metrics[0]["yoy_pct"] is not None and metrics[-1]["month"] == "2026-11"
    # Independent reconciliation of all SQL row-level measures.
    from math import isclose
    from statistics import mean
    for key in SOURCE.values():
        raw = [r[3] for r in records if r[1] == key]
        for i, r in enumerate((r for r in metrics if r["commodity"] == key), 12):
            ref = mean(raw[i-12:i])
            assert isclose(r["baseline"], ref)
            assert isclose(r["variance_pct"], 100*(raw[i]/ref-1), abs_tol=1e-10)
            assert isclose(r["yoy_pct"], 100*(raw[i]/raw[i-12]-1), abs_tol=1e-10)
    with (ROOT / "exposure_assumptions.csv").open(newline="") as f:
        assumptions = list(csv.DictReader(f))
    assert {a["commodity"] for a in assumptions} == set(SOURCE.values()) and len(assumptions) == len(SOURCE)
    for a in assumptions:
        a["annual_spend_usd"] = int(a["annual_spend_usd"])
        a["pass_through"] = float(a["pass_through"])
        assert a["annual_spend_usd"] >= 0 and 0 <= a["pass_through"] <= 1
    with (ROOT / "bi_metrics.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(metrics[0]))
        writer.writeheader()
        writer.writerows(metrics)
    payload = json.dumps({"series": metrics, "assumptions": assumptions}, separators=(",", ":"), allow_nan=False)
    template = (ROOT / "dashboard.template.html").read_text()
    assert template.count("__PAYLOAD__") == 1
    (ROOT / "index.html").write_text(template.replace("__PAYLOAD__", payload))
    print(f"{len(records)} source observations, {len(metrics)} dashboard observations; all SQL measures reconciled.")
    for r in metrics[-6:]:
        a = next(a for a in assumptions if a["commodity"] == r["commodity"])
        print(r["commodity"], round(r["variance_pct"], 2), round(a["annual_spend_usd"]/12*a["pass_through"]*r["variance_pct"]/100))
    
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("workbook", type=Path)
    build(ap.parse_args().workbook)
