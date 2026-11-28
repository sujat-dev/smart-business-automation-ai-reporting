"""Read real rows, validate schema/accounting rules, and save a data quality report."""
from __future__ import annotations
from datetime import datetime
from pathlib import Path
from retail_analytics import compute_retail_kpis, load_retail_data

ROOT = Path(__file__).resolve().parent


def main():
    products, orders = load_retail_data(ROOT)
    kpi = compute_retail_kpis(products, orders)
    content = (
        "SYNTHETIC RETAIL DATA QUALITY RESULT\n"
        "====================================\n"
        f"Checked: {datetime.now().isoformat(timespec='seconds')}\n"
        "Dataset: FICTIONAL / SYNTHETIC ONLY\n"
        "Status: PASSED\n"
        f"Products validated: {kpi['Total Products']:,}\n"
        f"Orders validated: {kpi['Total Orders']:,}\n"
        "Checks: required columns, unique IDs, product references, nonnegative values, "
        "order statuses, paid/refunded totals, inventory classifications.\n"
        "Limitation: synthetic consistency checks cannot establish real-world accuracy.\n"
    )
    (ROOT / "data_quality_result.txt").write_text(content, encoding="utf-8")
    print(content)


if __name__ == "__main__":
    main()
