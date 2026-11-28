"""Validation and accounting for a fully synthetic, single-line retail dataset."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

PRODUCTS = {
    "Product ID", "Product Name", "Category", "Unit Price (USD)",
    "Units In Stock", "Reorder Level", "Stock Status",
}
ORDERS = {
    "Order ID", "Order Date", "Product ID", "Units", "Order Value (USD)",
    "Gross Paid (USD)", "Refund Amount (USD)", "Order Status", "Region",
}
STATUSES = {"Completed", "Refunded", "Cancelled", "Pending"}


def load_retail_data(folder: Path):
    products = pd.read_csv(folder / "retail_products_demo.csv", encoding="utf-8-sig")
    orders = pd.read_csv(folder / "retail_orders_demo.csv", encoding="utf-8-sig")
    missing_products = PRODUCTS - set(products.columns)
    missing_orders = ORDERS - set(orders.columns)
    if missing_products or missing_orders:
        raise ValueError(f"Required columns missing. Products={sorted(missing_products)}; Orders={sorted(missing_orders)}")
    if products.empty or orders.empty:
        raise ValueError("Synthetic products/orders files must contain records")
    if products["Product ID"].duplicated().any() or orders["Order ID"].duplicated().any():
        raise ValueError("Duplicate Product ID or Order ID found")
    if not orders["Product ID"].isin(products["Product ID"]).all():
        raise ValueError("Orders refer to nonexistent Product IDs")
    if not orders["Order Status"].isin(STATUSES).all():
        raise ValueError("Unknown order statuses found")
    for col in ["Unit Price (USD)", "Units In Stock", "Reorder Level"]:
        products[col] = pd.to_numeric(products[col], errors="raise")
    for col in ["Units", "Order Value (USD)", "Gross Paid (USD)", "Refund Amount (USD)"]:
        orders[col] = pd.to_numeric(orders[col], errors="raise")
    orders["Order Date"] = pd.to_datetime(orders["Order Date"], errors="raise")
    if (products[["Unit Price (USD)", "Units In Stock", "Reorder Level"]] < 0).any().any():
        raise ValueError("Negative product price or stock")
    if (orders[["Units", "Order Value (USD)", "Gross Paid (USD)", "Refund Amount (USD)"]] < 0).any().any():
        raise ValueError("Negative order quantities or money")
    if not (orders["Units"] > 0).all():
        raise ValueError("Order quantity must be positive")
    paid_mask = orders["Order Status"].isin(["Completed", "Refunded"])
    refund_mask = orders["Order Status"].eq("Refunded")
    if ((orders.loc[paid_mask, "Gross Paid (USD)"] - orders.loc[paid_mask, "Order Value (USD)"]).abs() > 0.01).any():
        raise ValueError("Paid order totals are inconsistent")
    if (orders.loc[~paid_mask, "Gross Paid (USD)"].abs() > 0.01).any():
        raise ValueError("Unpaid orders contain recognized sales")
    if ((orders.loc[refund_mask, "Refund Amount (USD)"] - orders.loc[refund_mask, "Gross Paid (USD)"]).abs() > 0.01).any():
        raise ValueError("Full-refund orders are inconsistent")
    if (orders.loc[~refund_mask, "Refund Amount (USD)"].abs() > 0.01).any():
        raise ValueError("Refund amounts are present for non-refunded orders")
    stock_status = products.apply(lambda r: "Out of stock" if r["Units In Stock"] == 0 else ("Low stock" if r["Units In Stock"] <= r["Reorder Level"] else "In stock"), axis=1)
    if not stock_status.eq(products["Stock Status"]).all():
        raise ValueError("Product stock classifications are inconsistent")
    orders = orders.merge(products[["Product ID", "Product Name", "Category"]], on="Product ID", how="left", validate="many_to_one")
    orders["Net Sales (USD)"] = orders["Gross Paid (USD)"] - orders["Refund Amount (USD)"]
    return products, orders


def compute_retail_kpis(products: pd.DataFrame, orders: pd.DataFrame) -> dict:
    status = orders["Order Status"]
    completed = status.eq("Completed")
    refund = status.eq("Refunded")
    paid = completed | refund
    completed_count = int(completed.sum())
    refunded_count = int(refund.sum())
    gross = round(float(orders["Gross Paid (USD)"].sum()), 2)
    refund_total = round(float(orders["Refund Amount (USD)"].sum()), 2)
    net = round(gross - refund_total, 2)
    paid_orders = int(paid.sum())
    completed_skus = set(orders.loc[completed, "Product ID"])
    distinct_sold = int(products["Product ID"].isin(completed_skus).sum())
    return {
        "Total Products": len(products),
        "Products In Stock": int((products["Units In Stock"] > 0).sum()),
        "Products Out of Stock": int((products["Units In Stock"] == 0).sum()),
        "Products Low Stock": int((products["Stock Status"] == "Low stock").sum()),
        "Products With Completed Orders": distinct_sold,
        "Products Without Completed Orders": int(len(products) - distinct_sold),
        "Products With Completed Orders (%)": round(100 * distinct_sold / len(products), 2) if len(products) else 0.0,
        "Total Orders": len(orders),
        "Completed Orders": completed_count,
        "Refunded Orders": refunded_count,
        "Cancelled Orders": int(status.eq("Cancelled").sum()),
        "Pending Orders": int(status.eq("Pending").sum()),
        "Gross Paid Sales (USD)": gross,
        "Refund Amount (USD)": refund_total,
        "Net Sales (USD)": net,
        "Units Sold Net of Refunds": int(orders.loc[completed, "Units"].sum()),
        "Refund Rate (% of Paid Orders)": round(refunded_count / paid_orders * 100, 2) if paid_orders else 0.0,
        "Stock Availability (% of Products)": round(float((products["Units In Stock"] > 0).mean()) * 100, 2),
    }
