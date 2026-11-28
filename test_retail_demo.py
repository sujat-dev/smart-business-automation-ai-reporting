"""Offline validation for the synthetic retail demonstration data."""
from pathlib import Path
from retail_analytics import load_retail_data, compute_retail_kpis

folder = Path(__file__).resolve().parent
products, orders = load_retail_data(folder)
k = compute_retail_kpis(products, orders)
assert len(products) == 3200, 'Expected 3,200 synthetic products'
assert len(orders) == 18000, 'Expected 18,000 synthetic orders'
assert k['Total Orders'] == sum(k[x] for x in ['Completed Orders', 'Refunded Orders', 'Cancelled Orders', 'Pending Orders'])
assert abs(k['Gross Paid Sales (USD)'] - k['Refund Amount (USD)'] - k['Net Sales (USD)']) < 0.011
assert (products['Units In Stock'] >= 0).all()
assert (orders['Net Sales (USD)'] >= 0).all()
assert not (set(products.columns) & {'Email', 'Phone', 'Address', 'Customer Name'})
print('RETAIL DEMO TEST: PASSED')
print(f"Products: {len(products):,} | Orders: {len(orders):,}")
print(f"Net Sales (USD): ${k['Net Sales (USD)']:,.2f}")
print(f"Refund Rate: {k['Refund Rate (% of Paid Orders)']:.2f}%")
print('Dataset source: synthetic Python generation, no actual sales data.')
