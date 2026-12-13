from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "warehouse" / "energy.duckdb"
OUTPUT_PATH = ROOT / "reports" / "output" / "reconciliation_report.html"

QUERY = """
select
    report_date,
    source_consumption_mwh,
    mart_consumption_mwh,
    consumption_diff_mwh,
    source_consumption_records,
    mart_consumption_records,
    record_count_diff,
    source_generation_mwh,
    mart_generation_mwh,
    generation_diff_mwh,
    reconciliation_status,
    reconciled_at
from marts.fct_reconciliation_daily
order by report_date
"""

CSS = """
body { font-family: Segoe UI, Arial, sans-serif; margin: 2rem; color: #1f2933; }
h1 { margin-bottom: 0.2rem; }
.sub { color: #52606d; margin-bottom: 1.5rem; }
.verdict { padding: 1rem 1.25rem; border-radius: 6px; font-size: 1.15rem; font-weight: 600; margin-bottom: 1.5rem; }
.ok { background: #e3f9e5; color: #0e5814; }
.bad { background: #ffe3e3; color: #8a1c1c; }
.cards { display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 1.5rem; }
.card { background: #f5f7fa; border-radius: 6px; padding: 0.75rem 1rem; min-width: 11rem; }
.card .n { font-size: 1.4rem; font-weight: 600; }
.card .l { color: #52606d; font-size: 0.85rem; }
table { border-collapse: collapse; width: 100%; font-size: 0.85rem; }
th, td { border: 1px solid #d9e2ec; padding: 0.35rem 0.5rem; text-align: right; }
th { background: #243b53; color: white; position: sticky; top: 0; }
td:first-child, th:first-child { text-align: left; }
tr.mismatch td { background: #ffe3e3; }
.note { color: #52606d; font-size: 0.9rem; max-width: 60rem; margin-bottom: 1.5rem; }
"""


def fmt(value, decimals=2):
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:,.{decimals}f}"
    if isinstance(value, int):
        return f"{value:,}"
    return html.escape(str(value))


def load_rows():
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        cursor = con.execute(QUERY)
        columns = [c[0] for c in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    finally:
        con.close()


def build_html(rows):
    total = len(rows)
    mismatches = [r for r in rows if r["reconciliation_status"] != "MATCH"]
    matched = total - len(mismatches)
    consumption = sum(r["mart_consumption_mwh"] or 0 for r in rows)
    generation = sum(r["mart_generation_mwh"] or 0 for r in rows)
    first_day = rows[0]["report_date"] if rows else "-"
    last_day = rows[-1]["report_date"] if rows else "-"
    reconciled_at = rows[0]["reconciled_at"] if rows else "-"

    if mismatches:
        verdict_class = "bad"
        verdict = f"{len(mismatches)} of {total} days do not reconcile"
    else:
        verdict_class = "ok"
        verdict = f"All {total} days reconcile: raw source totals equal mart totals"

    table_rows = []
    for r in rows:
        css = "" if r["reconciliation_status"] == "MATCH" else ' class="mismatch"'
        table_rows.append(
            f"<tr{css}>"
            f"<td>{fmt(r['report_date'])}</td>"
            f"<td>{fmt(r['source_consumption_mwh'])}</td>"
            f"<td>{fmt(r['mart_consumption_mwh'])}</td>"
            f"<td>{fmt(r['consumption_diff_mwh'], 4)}</td>"
            f"<td>{fmt(r['source_consumption_records'])}</td>"
            f"<td>{fmt(r['mart_consumption_records'])}</td>"
            f"<td>{fmt(r['record_count_diff'])}</td>"
            f"<td>{fmt(r['source_generation_mwh'])}</td>"
            f"<td>{fmt(r['mart_generation_mwh'])}</td>"
            f"<td>{fmt(r['generation_diff_mwh'], 4)}</td>"
            f"<td>{html.escape(r['reconciliation_status'])}</td>"
            "</tr>"
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Energy reconciliation report</title>
<style>{CSS}</style>
</head>
<body>
<h1>Energy consumption reconciliation report</h1>
<div class="sub">Period {fmt(first_day)} to {fmt(last_day)} | Reconciled at {fmt(reconciled_at)} | Report generated {datetime.now():%Y-%m-%d %H:%M}</div>
<div class="verdict {verdict_class}">{html.escape(verdict)}</div>
<div class="cards">
<div class="card"><div class="n">{total}</div><div class="l">days checked</div></div>
<div class="card"><div class="n">{matched}</div><div class="l">days matched</div></div>
<div class="card"><div class="n">{len(mismatches)}</div><div class="l">days with mismatch</div></div>
<div class="card"><div class="n">{consumption:,.0f}</div><div class="l">total consumption MWh</div></div>
<div class="card"><div class="n">{generation:,.0f}</div><div class="l">total generation MWh</div></div>
</div>
<div class="note">Method: for each Europe/Berlin local day, totals computed directly from the raw SMARD tables are compared with the totals in the daily mart. Three checks run per day: consumption total, generation total and consumption record count. Totals may differ by at most 0.001 MWh (floating-point tolerance); record counts must match exactly. Data: SMARD (Bundesnetzagentur), public data.</div>
<table>
<thead><tr>
<th>Date</th><th>Source consumption MWh</th><th>Mart consumption MWh</th><th>Diff MWh</th>
<th>Source records</th><th>Mart records</th><th>Record diff</th>
<th>Source generation MWh</th><th>Mart generation MWh</th><th>Diff MWh</th><th>Status</th>
</tr></thead>
<tbody>
{chr(10).join(table_rows)}
</tbody>
</table>
</body>
</html>
"""


def main():
    rows = load_rows()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(build_html(rows), encoding="utf-8")
    matched = sum(1 for r in rows if r["reconciliation_status"] == "MATCH")
    print(f"Report written: {OUTPUT_PATH}")
    print(f"Days: {len(rows)}, matched: {matched}, mismatched: {len(rows) - matched}")


if __name__ == "__main__":
    main()