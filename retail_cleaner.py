"""Normalize simulated retail CSV records; do not infer missing sales or invent rows.

The generator creates well-formed input, so a normal run may require no changes.
This is an explicit reusable data-cleaning stage for the portfolio pipeline.
"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime
import pandas as pd
from retail_analytics import PRODUCTS, ORDERS

ROOT = Path(__file__).resolve().parent
TEXT_PRODUCT = ["Product ID", "Product Name", "Category", "SKU", "Stock Status", "Supplier"]
TEXT_ORDER = ["Order ID", "Product ID", "Order Status", "Region", "Channel", "Customer Segment"]
PRODUCT_NUM = ["Unit Price (USD)", "Units In Stock", "Reorder Level"]
ORDER_NUM = ["Units", "Unit Price (USD)", "Order Value (USD)", "Gross Paid (USD)", "Refund Amount (USD)"]


def prepare(filename, required, text_columns, numeric_columns):
    file = ROOT / filename
    if not file.is_file():
        raise FileNotFoundError("Missing generated retail CSV: " + filename)
    df = pd.read_csv(file, encoding="utf-8-sig", dtype=str)
    if df.empty or not required.issubset(df.columns):
        raise ValueError("Missing required retail fields in " + filename)
    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str).str.strip()
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="raise")
        if df[col].isna().any():
            raise ValueError(f"Missing numeric value in {filename}: {col}")
    for col in ["Units In Stock", "Reorder Level", "Units"]:
        if col in df.columns:
            if ((df[col] < 0) | (df[col] % 1 != 0)).any():
                raise ValueError(f"Quantity must be nonnegative integer: {col}")
            df[col] = df[col].astype(int)
    if "Order Date" in df.columns:
        df["Order Date"] = pd.to_datetime(df["Order Date"], errors="raise").dt.strftime("%Y-%m-%d")
    if df[text_columns].eq("").any().any():
        raise ValueError("Blank required IDs or labels in: " + filename)
    if df.duplicated(subset=["Product ID" if "Product ID" in df.columns and filename.startswith("retail_products") else "Order ID"]).any():
        raise ValueError("Duplicate retail primary IDs in: " + filename)
    return df


def main():
    products = prepare("retail_products_demo.csv", PRODUCTS, TEXT_PRODUCT, PRODUCT_NUM)
    orders = prepare("retail_orders_demo.csv", ORDERS, TEXT_ORDER, ORDER_NUM)
    if not orders["Product ID"].isin(products["Product ID"]).all():
        raise ValueError("An order refers to a missing product ID")
    # Normalize stock labels from measured quantities, never from claimed sales.
    products["Stock Status"] = [
        "Out of stock" if amount == 0 else ("Low stock" if amount <= threshold else "In stock")
        for amount, threshold in zip(products["Units In Stock"], products["Reorder Level"])
    ]
    # All input checks completed; now save predictable UTF-8 CSVs.
    products.to_csv(ROOT / "retail_products_demo.csv", index=False, encoding="utf-8-sig")
    orders.to_csv(ROOT / "retail_orders_demo.csv", index=False, encoding="utf-8-sig")
    lines = ["SYNTHETIC RETAIL DATA CLEANING RESULT", "=" * 40,
             f"Checked: {datetime.now().isoformat(timespec='seconds')}",
             f"Products normalized: {len(products):,}", f"Orders normalized: {len(orders):,}",
             "String whitespace normalized; dates and numeric data validated; stock statuses recalculated.",
             "Duplicate or malformed IDs are rejected, not silently removed.",
             "Dataset: SYNTHETIC / FICTIONAL only."]
    result = "\n".join(lines) + "\n"
    (ROOT / "retail_cleaning_result.txt").write_text(result, encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
