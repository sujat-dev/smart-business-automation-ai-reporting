
# Smart Business Retail Automation, AI Reporting & Diagnostics

**Python Automation | Data Quality | 3,200 Products | 18,000 Orders | Synthetic Sales & Refunds | Local Ollama AI | Hybrid AI Agent | Streamlit Dashboard**

> **Important:** All retail data in this project is fictional and synthetically generated. No real customer transactions, sales, profits, or company financial records are represented.

---

## Project Overview

Smart Business Retail Automation is an end-to-end Python portfolio project demonstrating automated data workflows, business analytics, local AI reporting, intelligent tool routing, and error diagnostics.

The system processes a synthetic retail dataset containing:

- **3,200 Products**
- **18,000 Orders**
- Sales and Refund Transactions
- Inventory and Stock Information
- Regional and Category Performance Data

The project combines Python automation, data validation, business reporting, a Streamlit dashboard, and locally running AI technology.

---

## Watch Project Demo

### Smart Business Automation — Video Walkthrough

[Watch the Portfolio Demo Video](demo/Smart_Business_Automation_Portfolio_Demo.mp4)

**Video duration:** Approximately 1 minute 42 seconds.

The video is an edited, captioned walkthrough demonstrating:

- Retail Business Analytics
- Automated Data Processing
- Interactive Dashboard
- AI-Assisted Reporting
- Hybrid AI Agent
- Error Detection and Troubleshooting

> The video uses portfolio previews and demonstration materials. It is not a live recording of a production application.

---

## Dashboard Preview

Explore the Smart Business Analytics dashboard through the following portfolio visualizations.

### 01 — Executive Overview

![Executive Overview](screenshots/01_Executive_Overview.png)

Executive-level analytics showing:

- 3,200 Products
- 18,000 Orders
- Net Sales
- Refund Amount
- Available and Out-of-Stock Products
- Monthly Sales Trends
- Order Status Distribution

### 02 — Orders & Sales

![Orders and Sales](screenshots/02_Orders_and_Sales.png)

Analyze simulated business performance through order statistics, sales comparisons, revenue trends, refunds, and category-level insights.

### 03 — Products & Stock

![Products and Stock](screenshots/03_Products_and_Stock.png)

Explore product inventory with stock monitoring, category analysis, product availability, and low-stock alerts.

### 04 — AI Insights & Agent

![AI Insights and Agent](screenshots/04_AI_Insights_and_Agent.png)

AI-assisted reporting, numerical validation, hybrid agent execution, and troubleshooting support.

> **Portfolio preview notice:** These visualizations are based on fictional synthetic data. Some images are presentation previews rather than direct application screenshots.

---

## Key Features

### 1. Automated Retail Data Generation

- Generate 3,200 fictional products.
- Generate 18,000 fictional orders.
- Create synthetic sales and refund transactions.
- Include product categories, prices, stock levels, and regional information.
- Reproduce demonstration datasets using a fixed random seed.

### 2. Automated Data Cleaning

- Normalize retail records.
- Standardize data fields.
- Validate product and order information.
- Prepare datasets for business analytics.

### 3. Business Analytics & Reporting

Generate business metrics including:

- Total Products
- Total Orders
- Completed Orders
- Refunded Orders
- Cancelled Orders
- Pending Orders
- Gross Paid Sales
- Refund Amount
- Net Sales
- Refund Rate
- Stock Availability
- Out-of-Stock Products
- Category-Level Sales

The project generates a business report with 18 verified numerical metrics.

### 4. Local AI Business Reporting

Uses **Ollama with Qwen3:0.6b** to generate AI-assisted business analysis.

AI reports can summarize calculated metrics and suggest potential business considerations.

All AI-generated narrative recommendations require human review.

### 5. Hybrid AI Agent

The project includes an approved-tool Hybrid AI Agent that can perform supported retail analysis tasks.

Available tools include:

- `show_metrics`
- `sales_summary`
- `stock_alerts`
- `generate_report`
- `validate_report`

Recognized instructions are routed using predefined rules.

Ambiguous instructions may use local AI suggestions and require confirmation before tool execution.

### 6. Interactive Streamlit Dashboard

Includes four dashboard sections:

1. Executive Overview
2. Orders & Sales
3. Products & Stock
4. AI Insights & Agent

Dashboard functionality includes interactive filters, KPI cards, Plotly charts, data tables, downloadable results, and an automation control panel.

### 7. Automated Error Diagnostics

The project includes a troubleshooting system using `diagnostics.py`.

When supported workflow or agent failures occur, the system generates local text reports containing:

- Failed workflow step
- Error type and message
- Relevant technical details
- Possible causes
- Suggested troubleshooting steps
- ChatGPT-ready error summary

Error reports are saved locally and are not automatically sent to external AI services.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Automation and workflow execution |
| Pandas | Data processing and business analytics |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| Ollama | Local AI runtime |
| Qwen3:0.6b | AI reporting and agent assistance |
| CSV | Data storage and reporting |
| GitHub | Portfolio hosting and version control |

---

## System Architecture

```text
Synthetic Retail Data Generator
             |
             v
3,200 Products + 18,000 Orders
             |
             v
      Data Cleaning
             |
             v
     Data Quality Check
             |
             v
     Business Analytics
             |
             v
       Business Report
             |
             v
    Local Ollama AI Report
             |
             v
     AI Report Validation
             |
             v
   Interactive Dashboard

   Hybrid AI Agent
          |
          v
   Approved Retail Tools

   Error Diagnostics
          |
          v
   Troubleshooting TXT Reports
```

---

## Project Structure

```text
SmartBusinessPortfolio/
|
|-- dashboard.py
|-- main.py
|-- run_full_workflow.py
|-- generate_retail_demo.py
|-- retail_cleaner.py
|-- retail_quality.py
|-- retail_report.py
|-- retail_analytics.py
|
|-- local_ai_report.py
|-- validate_ai_report.py
|-- AIagent.py
|-- diagnostics.py
|
|-- retail_products_demo.csv
|-- retail_orders_demo.csv
|-- retail_business_report_demo.csv
|-- retail_category_sales_demo.csv
|
|-- test_retail_demo.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|
|-- ERROR_REPORTS_GUIDE.md
|-- RETAIL_DEMO_GUIDE.md
|
|-- screenshots/
|   |-- 01_Executive_Overview.png
|   |-- 02_Orders_and_Sales.png
|   |-- 03_Products_and_Stock.png
|   |-- 04_AI_Insights_and_Agent.png
|
|-- demo/
    |-- README.md
    |-- Smart_Business_Automation_Portfolio_Demo.mp4
```

Some report and log files are created automatically when the workflow runs.

---

## Installation

### Requirements

- Python 3.12 or newer
- Streamlit and required Python packages
- Ollama for local AI features
- Qwen3:0.6b model for AI reporting

No paid AI API or cloud subscription is required.

### Step 1 — Clone the Repository

```bash
git clone https://github.com/sujat-dev/smart-business-automation-ai-reporting.git
```

Open the project directory:

```bash
cd smart-business-automation-ai-reporting
```

### Step 2 — Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 3 — Test the Retail Dataset

```bash
python test_retail_demo.py
```

### Step 4 — Launch the Dashboard

```bash
python -m streamlit run dashboard.py
```

Open the local dashboard:

http://localhost:8501

The included synthetic CSV files allow the dashboard preview to run without Ollama.

---

## Run Full Automation with Local AI

Install Ollama:

https://ollama.com/

Download the local AI model:

```bash
ollama pull qwen3:0.6b
```

Test the model:

```bash
ollama run qwen3:0.6b "Reply with OK"
```

Run the complete automated workflow:

```bash
python run_full_workflow.py --mode demo
```

The workflow performs:

1. Synthetic Retail Data Generation
2. Data Cleaning
3. Data Quality Validation
4. Business KPI Reporting
5. Local AI Report Generation
6. AI Report Validation
7. Output File Verification

Launch the dashboard:

```bash
python -m streamlit run dashboard.py
```

You can also use the **Run Full Retail + AI Automation** button in the dashboard sidebar.

---

## Run Without Ollama

To run the core data automation without AI reporting:

```bash
python main.py --mode demo
```

To regenerate the synthetic dataset:

```bash
python generate_retail_demo.py
```

The retail data generator works locally without a paid AI API.

---

## Hybrid AI Agent Examples

Launch the agent:

```bash
python AIagent.py
```

Example instructions:

```text
Show my business metrics

Show sales and refunds

Check out of stock

Generate an AI business report

Validate my AI report
```

The agent uses approved Python tools for supported operations.

It does not execute arbitrary shell commands based on user instructions.

---

## Business Metric Definitions

### Gross Paid Sales

Amounts paid for Completed or Refunded orders.

### Refund Amount

Payments returned for simulated Refunded orders.

### Net Sales

Gross Paid Sales minus Refund Amount.

### Refund Rate

Refunded Orders divided by Paid Orders.

### Stock Availability

Products with a positive current stock quantity divided by Total Products.

These calculations describe synthetic retail scenarios, not real-world company performance.

---

## AI Report Validation

The validation module checks 18 labeled numerical metrics against calculated source data.

It can also flag selected potentially unsupported AI-generated claims.

**Important:** Passing numerical validation does not mean every sentence in an AI-generated report is correct.

Human review is required before business use.

---

## Automatic Error Reporting

If a supported workflow failure occurs, the diagnostics module can create:

```text
error_reports/
|
|-- latest_error_report.txt
|-- error_YYYYMMDD_*.txt
```

The report includes the failed step, technical error, possible explanations, suggested fixes, and a ChatGPT-ready troubleshooting summary.

Test the diagnostic system:

```bash
python diagnostics.py --demo
```

See [Error Reports Guide](ERROR_REPORTS_GUIDE.md).

The diagnostic system provides troubleshooting assistance but does not automatically repair source code.

---

## Demo Dataset Disclaimer

This repository uses completely fictional retail data.

The included orders, products, sales, refunds, regions, and business metrics do not represent an actual business.

The project is intended to demonstrate automation, data engineering support, dashboard development, and AI-assisted reporting workflows.

No confidential customer records are included in the synthetic sample datasets.

---

## GitHub Portfolio Information

The GitHub repository provides:

- Python Source Code
- Sample Retail Dataset
- Automation Workflow
- Local AI Agent
- Interactive Dashboard Code
- Dashboard Portfolio Images
- Demonstration Video
- Technical Documentation
- Troubleshooting System

**Note:** GitHub hosts the source code and files, not a permanently running Streamlit application.

Users can run the dashboard locally using the installation instructions.

The legacy Google Sheets Connected Mode is not supported for this retail schema.

---

## Limitations

This is an educational and portfolio demonstration rather than a production finance system.

Synthetic orders do not establish actual customer demand.

Inventory figures represent simulated snapshots rather than a complete transactional inventory ledger.

AI-generated text may contain unsupported claims.

The validation system checks selected numerical and keyword-based conditions, not every possible factual error.

Error reporting is best effort and cannot guarantee detection of every application failure.

---

## Portfolio Project Summary

**Project Name:** Smart Business Retail Automation, AI Reporting & Diagnostics

**Project Type:** Python Automation and AI-Assisted Business Analytics

**Dataset:** 3,200 Synthetic Products and 18,000 Synthetic Orders

**Technologies:** Python, Pandas, Streamlit, Plotly, Ollama, Qwen3

**Main Capabilities:** Data Automation, Retail Analytics, AI Reporting, Hybrid Agent, Data Validation, and Error Diagnostics

### CV Project Description

Developed an end-to-end Python automation portfolio project processing 3,200 synthetic products and 18,000 orders, featuring automated data cleaning, retail KPI analysis, local Ollama AI reporting, hybrid tool-based agent routing, an interactive Streamlit dashboard, and automated error diagnostics.

---

**Disclaimer:** All business data and results are fictional and included exclusively for educational and portfolio demonstration purposes.
