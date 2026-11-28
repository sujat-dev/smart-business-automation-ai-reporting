"""Create a reproducible, explicitly synthetic retail portfolio dataset.

Only fictional CSV files are written. The old 20-book pipeline is not used.
Never represent these rows as real company sales, customers, or stock records.
"""
from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

from retail_analytics import load_retail_data, compute_retail_kpis

BASE = Path(__file__).resolve().parent
SEED = 20261128
PRODUCT_COUNT = 3200
ORDER_COUNT = 18000
START = date(2026, 1, 1)
END = date(2026, 11, 27)

CATEGORY_CATALOG = {
    "Electronics": (["Wireless Mouse", "Bluetooth Speaker", "USB-C Hub", "Laptop Stand", "Smart Charger", "Headphones"], (18, 240)),
    "Home & Kitchen": (["Storage Organizer", "Desk Lamp", "Coffee Maker", "Cookware Set", "Kitchen Scale", "Air Purifier"], (12, 185)),
    "Fashion": (["Everyday Hoodie", "Cotton Shirt", "Canvas Backpack", "Running Jacket", "Sneakers", "Winter Scarf"], (10, 160)),
    "Beauty": (["Face Cleanser", "Hand Lotion", "Hair Care Set", "Skin Serum", "Sunscreen", "Bath Essentials"], (6, 85)),
    "Sports": (["Yoga Mat", "Training Gloves", "Resistance Bands", "Water Bottle", "Dumbbell Set", "Gym Bag"], (9, 140)),
    "Books": (["Business Handbook", "Design Guide", "Learning Workbook", "Modern Novel", "Recipe Collection", "Science Reader"], (7, 55)),
    "Toys & Games": (["Puzzle Kit", "Board Game", "Building Blocks", "Model Vehicle", "Activity Set", "Strategy Game"], (8, 100)),
    "Grocery": (["Coffee Beans", "Snack Pack", "Organic Tea", "Breakfast Mix", "Pasta Bundle", "Spice Collection"], (4, 48)),
    "Office": (["Notebook Set", "Desk Organizer", "Sticky Notes Pack", "Pen Collection", "Document Tray", "Office Toolkit"], (5, 95)),
}
PRODUCT_HEADERS = [
    "Product ID", "Product Name", "Category", "SKU", "Unit Price (USD)",
    "Units In Stock", "Reorder Level", "Stock Status", "Supplier",
]
ORDER_HEADERS = [
    "Order ID", "Order Date", "Product ID", "Units", "Unit Price (USD)",
    "Order Value (USD)", "Gross Paid (USD)", "Refund Amount (USD)",
    "Order Status", "Region", "Channel", "Customer Segment",
]


def write_csv(path: Path, headers: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def build_data():
    rng = random.Random(SEED)
    categories = list(CATEGORY_CATALOG)
    products = []
    for i in range(1, PRODUCT_COUNT + 1):
        cat = categories[(i * 17 + i // 9) % len(categories)]
        names, (min_price, max_price) = CATEGORY_CATALOG[cat]
        product_name = f"{names[i % len(names)]} — Demo {i:04d}"
        price = round(rng.uniform(min_price, max_price) + 0.009, 2)
        reorder_level = rng.randint(10, 38)
        stock_draw = rng.random()
        if stock_draw < 0.12:
            stock_qty = 0
        elif stock_draw < 0.29:
            stock_qty = rng.randint(1, reorder_level)
        else:
            stock_qty = rng.randint(reorder_level + 1, 520)
        state = "Out of stock" if stock_qty == 0 else ("Low stock" if stock_qty <= reorder_level else "In stock")
        products.append({
            "Product ID": f"P{i:05d}", "Product Name": product_name,
            "Category": cat, "SKU": f"DEMO-{i:05d}",
            "Unit Price (USD)": f"{price:.2f}",
            "Units In Stock": stock_qty, "Reorder Level": reorder_level,
            "Stock Status": state, "Supplier": f"Synthetic Supplier {i % 27 + 1:02d}",
        })

    orders = []
    days = (END - START).days
    for n in range(1, ORDER_COUNT + 1):
        # Popularity is intentionally skewed to make top-product charts useful.
        idx = int((rng.random() ** 2.0) * len(products))
        product = products[min(idx, len(products) - 1)]
        units = rng.choices([1, 2, 3, 4, 5], weights=[55, 25, 12, 6, 2])[0]
        unit_price = float(product["Unit Price (USD)"])
        order_value = round(units * unit_price, 2)
        status = rng.choices(
            ["Completed", "Refunded", "Cancelled", "Pending"],
            weights=[82, 6, 8, 4],
        )[0]
        paid = order_value if status in ("Completed", "Refunded") else 0.0
        refunded = order_value if status == "Refunded" else 0.0
        order_date = START + timedelta(days=rng.randrange(days + 1))
        orders.append({
            "Order ID": f"ORD-{n:06d}", "Order Date": order_date.isoformat(),
            "Product ID": product["Product ID"], "Units": units,
            "Unit Price (USD)": f"{unit_price:.2f}",
            "Order Value (USD)": f"{order_value:.2f}",
            "Gross Paid (USD)": f"{paid:.2f}",
            "Refund Amount (USD)": f"{refunded:.2f}",
            "Order Status": status,
            "Region": rng.choices(["North", "South", "East", "West", "Central"], weights=[23, 25, 19, 22, 11])[0],
            "Channel": rng.choices(["Website", "Mobile App", "Marketplace"], weights=[48, 36, 16])[0],
            "Customer Segment": rng.choice(["New", "Returning"]),
        })
    return products, orders


def main():
    products, orders = build_data()
    write_csv(BASE / "retail_products_demo.csv", PRODUCT_HEADERS, products)
    write_csv(BASE / "retail_orders_demo.csv", ORDER_HEADERS, orders)

    product_frame, order_frame = load_retail_data(BASE)
    kpis = compute_retail_kpis(product_frame, order_frame)
    rows = [{"Metric": key, "Value": value} for key, value in kpis.items()]
    write_csv(BASE / "retail_business_report_demo.csv", ["Metric", "Value"], rows)
    print("SUCCESS: SYNTHETIC retail demo dataset generated.")
    print(f"Products: {len(products):,} | Orders: {len(orders):,}")
    print(f"Gross Paid Sales (USD): ${kpis['Gross Paid Sales (USD)']:,.2f}")
    print(f"Refund Amount (USD): ${kpis['Refund Amount (USD)']:,.2f}")
    print(f"Net Sales (USD): ${kpis['Net Sales (USD)']:,.2f}")
    print("Files: retail_products_demo.csv, retail_orders_demo.csv, retail_business_report_demo.csv")
    print("IMPORTANT: This is made-up sample data, not real transactions or scraped sales.")


if __name__ == "__main__":
    main()
