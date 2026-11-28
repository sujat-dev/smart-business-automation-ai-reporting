# Unified Synthetic Retail Dataset Guide

All demo tables and reports are created from **the same fictional product and order records**. This release replaces the older 20-book pipeline; there is no separate live scraping mode.

## Data tables

- `retail_products_demo.csv`: 3,200 fictional SKUs; category, price, stock, reorder level, supplier alias.
- `retail_orders_demo.csv`: 18,000 fictional, single-product order transactions across dates, statuses, regions, and channels.
- `retail_cleaning_result.txt`: results of normalizing product/order records.
- `retail_business_report_demo.csv`: 18 verified accounting and inventory KPIs.
- `retail_category_sales_demo.csv`: category-level synthetic net sales.
- `data_quality_result.txt`: results of deterministic schema, unique-ID, foreign-key, stock-state and accounting checks.
- `local_ai_business_summary.md`: derived metrics and AI-generated prose; **not pre-generated or approved** in the repository. Run the Ollama workflow to create it.
- `ai_validation_result.txt`: numerical comparisons and keyword-based review flags, created after local AI report.

## Commands

```bash
python -m pip install -r requirements.txt
python test_retail_demo.py
python main.py --mode demo
ollama pull qwen3:0.6b
python run_full_workflow.py --mode demo
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

The dashboard displays generated sample CSVs **without Ollama**. Full AI/report validation requires a working local Ollama service. `--mode connected` is not implemented for these retail CSVs; no old book-specific Google Sheets receiver should be used.

## Definitions and ethics

- Net sales = gross paid − refunds; a Refunded order is fully refunded.
- Cancelled/Pending orders do not count as paid sales.
- Stock is current inventory; no direct claim of unit-level sell-through is possible from snapshots.
- A product with at least one Completed order is not evidence that its entire stock was sold.
- Refund rate counts refunded orders among paid orders; it is **not** percent of revenue refunded.
- Regional/channel patterns in this data are fictional and do not indicate real demand.
- Every Screenshot, GitHub README, and CV demo presentation must label the retail data **SYNTHETIC**.
