"""Generate the business report from the same products and orders used by dashboard/AI."""
from __future__ import annotations
import csv
from datetime import datetime
from pathlib import Path
from retail_analytics import compute_retail_kpis, load_retail_data

ROOT = Path(__file__).resolve().parent


def main():
    products, orders = load_retail_data(ROOT)
    kpis = compute_retail_kpis(products, orders)
    output = ROOT / "retail_business_report_demo.csv"
    with output.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Metric", "Value"])
        for key, value in kpis.items():
            writer.writerow([key, value])

    # Facts, not opinions; these are used to construct grounded AI prompts.
    category = (orders.groupby("Category")["Net Sales (USD)"].sum()
                .sort_values(ascending=False).reset_index())
    category.to_csv(ROOT / "retail_category_sales_demo.csv", index=False, encoding="utf-8-sig")
    print("RETAIL BUSINESS REPORT GENERATED")
    print(f"Products: {kpis['Total Products']:,}; Orders: {kpis['Total Orders']:,}")
    print(f"Net sales: ${kpis['Net Sales (USD)']:,.2f}; Refunds: ${kpis['Refund Amount (USD)']:,.2f}")
    print("Generated: retail_business_report_demo.csv, retail_category_sales_demo.csv")
    print("WARNING: ALL SALES AND ORDERS ARE SYNTHETIC, NOT REAL TRANSACTIONS")


if __name__ == "__main__":
    main()
