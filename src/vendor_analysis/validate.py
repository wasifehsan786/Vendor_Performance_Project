"""Automated checks that the raw data and the summary tables are complete and consistent."""

from dataclasses import dataclass, field

import duckdb

from . import config, db


@dataclass
class Report:
    results: list = field(default_factory=list)

    def check(self, name: str, passed: bool, detail: str = "") -> None:
        self.results.append((name, bool(passed), detail))

    @property
    def ok(self) -> bool:
        return all(p for _, p, _ in self.results)

    def __str__(self) -> str:
        lines = [f"  [{'PASS' if p else 'FAIL'}] {n}" + (f"  ({d})" if d else "") for n, p, d in self.results]
        passed = sum(p for _, p, _ in self.results)
        lines.append(f"\n{passed} of {len(self.results)} checks passed.")
        return "\n".join(lines)


def close(a: float, b: float) -> bool:
    """Equal to the cent, or to one part in a billion for large totals (sums of millions of
    rows differ in the last digits depending on the order the machine adds them)."""
    return abs(a - b) <= max(0.01, 1e-9 * abs(a))


def run(con: duckdb.DuckDBPyConnection, expected_rows: dict | None = None) -> Report:
    """Run every check. The summary tables must already exist (db.build_summaries)."""
    r = Report()
    one = lambda sql: con.execute(sql).fetchone()[0]

    for table, expected in (expected_rows or config.EXPECTED_ROWS).items():
        n = one(f"SELECT COUNT(*) FROM {table}")
        r.check(f"{table}: {expected:,} rows", n == expected, f"{n:,}")

    for name, passed, failing in con.execute(db.sql_file("01_data_checks.sql")).fetchall():
        r.check(name, passed, f"{failing} failing" if failing else "")

    diff = one("SELECT difference FROM (" + db.sql_file("04_inventory_reconciliation.sql").rstrip().rstrip(";") + ")")
    r.check("opening stock + bought - sold = closing stock", diff == 0, f"difference {diff:,} units")

    raw_sales = one("SELECT SUM(SalesDollars) FROM sales")
    sum_sales = one("SELECT SUM(sales_dollars) FROM vendor_brand_summary")
    r.check("summary keeps every sales dollar", close(raw_sales, sum_sales), f"${sum_sales:,.2f}")

    raw_purch = one("SELECT SUM(Dollars) FROM purchases WHERE PurchasePrice > 0")
    sum_purch = one("SELECT SUM(purchase_dollars) FROM vendor_brand_summary")
    r.check("summary keeps every purchase dollar", close(raw_purch, sum_purch), f"${sum_purch:,.2f}")

    raw_freight = one("""SELECT SUM(Freight) FROM vendor_invoice
                         WHERE VendorNumber IN (SELECT VendorNumber FROM purchases WHERE PurchasePrice > 0)""")
    sum_freight = one("SELECT SUM(freight_allocated) FROM vendor_brand_summary")
    r.check("freight is allocated once, not repeated per brand", close(raw_freight, sum_freight),
            f"${sum_freight:,.2f}")

    missing_cost = one("SELECT COUNT(*) FROM vendor_brand_summary WHERE unit_cost IS NULL AND sales_qty > 0")
    r.check("every product sold has a unit cost", missing_cost == 0, f"{missing_cost} missing")

    dupes = one("SELECT COUNT(*) - COUNT(DISTINCT (vendor_number, brand)) FROM vendor_brand_summary")
    r.check("one row per vendor and brand", dupes == 0)

    gp_ok = one("SELECT max(abs(gross_profit - (sales_dollars - cogs))) FROM vendor_brand_summary")
    r.check("gross profit = sales - cost of goods sold", gp_ok < 1e-6)

    vendor_total = one("SELECT SUM(sales_dollars) FROM vendor_summary")
    r.check("vendor summary adds up to the product summary", close(vendor_total, sum_sales))
    return r


if __name__ == "__main__":
    con = db.connect(read_only=True)
    report = run(con)
    print(report)
    raise SystemExit(0 if report.ok else 1)
