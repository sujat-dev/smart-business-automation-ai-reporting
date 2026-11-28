# Smart Business Retail Automation, AI Reporting & Diagnostics

**Python Automation | Data Quality | 3,200 Products | 18,000 Orders | Synthetic Sales & Refunds | Local Ollama AI | Tool-Using Agent | Streamlit**

> **Important — fully fictional data.** Every product, order, amount, refund, region and SKU in this repository was generated using a fixed random seed for a portfolio demonstration. **No real sales, customers, profit, or business performance is represented.** Do not use the artificial KPIs as evidence of actual demand.

---

## Dashboard Preview

A professional retail business analytics portfolio showcasing automated data workflows, sales analysis, inventory monitoring, local AI reporting, and intelligent agents.

### 01 — Executive Overview

![Executive Overview](screenshots/01_Executive_Overview.png)

Overview of synthetic retail KPIs, including 3,200 products, 18,000 orders, sales, refunds, stock availability, monthly performance and order status.

### 02 — Orders & Sales

![Orders and Sales](screenshots/02_Orders_and_Sales.png)

Sales performance, completed and refunded orders, revenue analysis, product comparisons, and business performance visualizations.

### 03 — Products & Stock

![Products and Stock](screenshots/03_Products_and_Stock.png)

Product inventory monitoring, stock availability, low-stock alerts, category analysis and inventory insights.

### 04 — AI Insights & Agent

![AI Insights and Agent](screenshots/04_AI_Insights_and_Agent.png)

Local AI-assisted business reporting, report validation, hybrid AI agent tool execution, and troubleshooting support.

> **Portfolio visualization notice:** These images are presentation previews based on fictional synthetic retail data. They are not evidence of real business operations or screenshots of a hosted production application.

---

## What this project does

One **unified retail dataset** powers every active stage: data generation, cleaning, quality checks, business metrics, local AI analysis, AI report validation, an approved-tool Hybrid AI Agent, a Streamlit dashboard, and automatic troubleshooting TXT files.

- **3,200 simulated products**, including SKU, category, unit price, snapshot stock quantity, reorder level, and supplier alias.
- **18,000 simulated single-product orders**, including date, status (Completed / Refunded / Cancelled / Pending), channel, region, quantity, gross paid, full refunds, and net sales.
- Verified **Retail Business Report** with 18 metrics, plus category-level sales CSV.
- **AI Business Report** generated locally using Ollama `qwen3:0.6b`; business facts are calculated by Python, while AI prose **requires human review**.
- **Rule-based AI Validation** verifies all 18 numbers in the verified-metrics section against the underlying CSV rows and flags selected risky AI claims. It does not check every factual statement in AI prose.
- **Hybrid AI Agent** with `show_metrics`, `sales_summary`, `stock_alerts`, `generate_report`, and `validate_report` tools. Recognized commands use rules; ambiguous requests use local Ollama for suggestions and always require user confirmation before tool execution.
- Streamlit Dashboard with **Executive Overview**, **Orders & Sales**, **Products & Stock**, **AI Insights & Agent**, filters, charts, exportable tables, and a full-workflow button.
- `diagnostics.py` creates local troubleshooting reports for captured workflow and agent failures, including a privacy-conscious summary that can be copied to ChatGPT.

## System workflow

```text
generate_retail_demo.py
    |
    v
retail_products_demo.csv + retail_orders_demo.csv
    |
    v
retail_cleaner.py
    |
    v
retail_quality.py
    |
    v
retail_report.py
    |
    v
local_ai_report.py [Ollama]
    |
    v
validate_ai_report.py
    |
    v
dashboard.py [Streamlit]

AIagent.py
    |
    +-- Approved Retail Analysis Tools

diagnostics.py
    |
    +-- error_reports/latest_error_report.txt
```

`main.py --mode demo` performs **data generation + cleaning + quality + analytics**.

`run_full_workflow.py --mode demo` additionally generates an Ollama AI report and validates it.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Workflow automation and business logic |
| Pandas | Data cleaning, analysis and reporting |
| Streamlit | Interactive business analytics dashboard |
| Plotly | Business data visualization |
| Ollama | Local AI model execution |
| Qwen3:0.6b | AI-assisted analysis and agent routing |
| CSV | Demo datasets and business reports |
| GitHub | Source code and portfolio documentation |

## Local requirements

- Windows, macOS, or Linux with **Python 3.12+** (tested with Python 3.12 syntax).
- Local Ollama and its `qwen3:0.6b` model for AI report generation and optional intent fallback.
- Internet is needed only to obtain/install dependencies and the Ollama model initially; **synthetic retail data generation itself works offline**.
- No credit card, cloud key, Google Sheets connection, or paid AI API is needed.

## Quick start — Dashboard preview, no Ollama needed

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Test the synthetic retail dataset:

```bash
python test_retail_demo.py
```

Launch the dashboard:

```bash
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

Open:

**http://localhost:8501**

The bundled, pre-generated synthetic CSVs make the dashboard viewable immediately, even without local AI.

## Run entire automation with local AI

First install Ollama from [ollama.com](https://ollama.com/) and download the model:

```bash
ollama pull qwen3:0.6b
```

Test the model:

```bash
ollama run qwen3:0.6b "Reply with OK"
```

Run the complete business automation:

```bash
python run_full_workflow.py --mode demo
```

Launch the dashboard:

```bash
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

You may also use **Run Full Retail + AI Automation** in the dashboard sidebar.

This recalculates all **retail** data and reports; it **does not** run any legacy book-scraping script.

Run only the data pipeline without Ollama:

```bash
python main.py --mode demo
```

Re-generate exactly the same simulated dataset whenever needed:

```bash
python generate_retail_demo.py
```

## Sample accounting definitions

- **Gross paid sales** = paid amounts on Completed or Refunded orders; Cancelled and Pending orders have zero gross paid.
- **Refund amount** = full payment returned for each simulated Refunded order.
- **Net sales** = gross paid sales − refund amount.
- **Refund rate** = number of Refunded orders ÷ number of paid orders (Completed + Refunded).
- **Stock availability** = catalog products whose current snapshot stock is above zero ÷ total catalog products.
- **Products with completed orders** = distinct products in at least one Completed order. **Not** the proportion of inventory units historically sold.
- The project does **not** claim profit, gross margin, actual customer demand, or causes of business performance.

## Hybrid Agent examples

In the **AI Insights & Agent** tab (or run `python AIagent.py`):

```text
Show my business metrics
Show sales and refunds
Check out of stock
Generate an AI business report
Validate my AI report
```

Only these approved tools can run.

Ambiguous natural-language commands use local model suggestions **followed by confirmation**.

The displayed confidence from the model is not a calibrated confidence score.

## Automatic Error Reports

When captured workflow/agent errors occur, files appear in the local `error_reports/` folder:

- `latest_error_report.txt` — most recent reported failure, likely causes, suggested checks, and a ready-to-share summary.
- `error_YYYYMMDD_*.txt` — history of previous reported failures.

Try a safe simulation:

```bash
python diagnostics.py --demo
```

See [ERROR_REPORTS_GUIDE.md](ERROR_REPORTS_GUIDE.md).

These are **best-effort diagnostic hints**, not automatic code repair; some crashes may not be recorded.

Reports are **not uploaded anywhere**.

Inspect the report and remove any private information before sharing.

## Public GitHub portfolio notes

- Sample CSVs are synthetic and contain no personal identifying customer fields.
- `.gitignore` prevents committed logs, caches, and error reports for new files; still inspect tracked files before upload.
- An API key or private Google Sheets receiver is **not** required.
- The **legacy Google Sheets Connected Mode is intentionally not supported for this new retail schema**. `--mode connected` exits with an explicit message rather than silently uploading incorrect data.
- GitHub hosts the code; it does not automatically host a public live Streamlit server.
- Run locally or deploy later to an appropriate hosting provider with security controls.
- Portfolio images should clearly label data as synthetic.

## Limitations

Portfolio/educational demo, not a production finance system.

Randomized demo orders are not real demand.

Inventory is a synthetic snapshot, not a transactional stock ledger.

Model output can invent details; validation only verifies a specific numerical block plus selected keywords.

Use manual review before any business use.

---

## Portfolio Project Summary

**Project:** Smart Business Retail Automation, AI Reporting & Diagnostics

**Focus:** Python Automation, Data Workflows, Business Analytics, Local AI and Intelligent Tool Routing

**Dataset:** 3,200 synthetic products and 18,000 synthetic orders

**Interface:** Interactive Streamlit Dashboard

**AI:** Local Ollama Qwen3 Model

**Diagnostics:** Automated Error Reporting and Troubleshooting Assistance

### Suggested CV Description

Built a local Python data workflow with a synthetic 3,200-product / 18,000-order retail dataset, automated KPI analysis, Ollama reporting, approved-tool hybrid agent routing, Streamlit dashboard, and failure diagnostics.

---

**Disclaimer:** All retail data and business results in this repository are fictional and provided exclusively for portfolio demonstration and educational purposes.
