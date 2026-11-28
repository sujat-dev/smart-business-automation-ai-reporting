"""Ground a local Ollama report in verified synthetic retail accounting metrics."""
from __future__ import annotations
import csv
import os
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import requests
from retail_analytics import compute_retail_kpis, load_retail_data

ROOT = Path(__file__).resolve().parent
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "qwen3:0.6b")
OLLAMA_URL = os.environ.get("OLLAMA_GENERATE_URL", "http://127.0.0.1:11434/api/generate")
METRICS_FILE = ROOT / "retail_business_report_demo.csv"
OUTPUT_FILE = ROOT / "local_ai_business_summary.md"


def verified_retail_metrics() -> dict:
    products, orders = load_retail_data(ROOT)
    calculated = compute_retail_kpis(products, orders)
    if not METRICS_FILE.is_file():
        raise FileNotFoundError("Retail report CSV missing; run python main.py --mode demo first")
    with METRICS_FILE.open("r", newline="", encoding="utf-8-sig") as file:
        stored = {row["Metric"].strip(): Decimal(row["Value"].strip()) for row in csv.DictReader(file)}
    if set(stored) != set(calculated):
        raise ValueError("Retail summary metrics do not match computed metric list; rerun retail_report.py")
    for label, value in calculated.items():
        if abs(stored[label] - Decimal(str(value))) > Decimal("0.01"):
            raise ValueError(f"Retail summary differs from source transactions for metric: {label}")
    return calculated


def main():
    metrics = verified_retail_metrics()
    product_rows, order_rows = load_retail_data(ROOT)
    top = (order_rows.groupby("Category")["Net Sales (USD)"].sum()
           .sort_values(ascending=False).head(3))
    metric_text = "\n".join(f"- {key}: {value}" for key, value in metrics.items())
    top_text = "\n".join(f"- {category}: USD {value:.2f}" for category, value in top.items())
    prompt = f"""/no_think
You are a careful business analyst reviewing ENTIRELY SYNTHETIC retail demo data.
These metrics were computed by Python from 3,200 simulated products and 18,000 fictional orders.
They are not real transactions; never imply that this is an actual company.

Verified numeric metrics:
{metric_text}

Top three simulated categories by net sales:
{top_text}

Prepare a concise report in English (up to 230 words) with headings:
1. Executive Summary
2. Sales and Refunds
3. Inventory and Orders
4. Three Conditional Recommendations

Rules:
- All numbers must be based on the supplied facts.
- Net sales = paid gross sales - refunded full order amounts.
- Stock levels are a snapshot; do not confuse stock with historically unsold units.
- 'Products With Completed Orders' means distinct catalog products with at least one completed order, NOT percentage of inventory units sold.
- No invented causes, margins, profits, demand, customer behavior, trends outside the given sample, or real-world claims.
- Clearly label the scenario SYNTHETIC / FICTIONAL.
- Suggestions must be conditional, not assertions of actual business causes.
- Avoid repeating the whole metric table; do not include hidden reasoning.
"""
    print("LOCAL SYNTHETIC RETAIL AI REPORT AUTOMATION")
    print(f"Validated: {metrics['Total Products']:,} products and {metrics['Total Orders']:,} orders")
    print("Connecting to Ollama model:", MODEL_NAME)
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME, "prompt": prompt, "stream": False, "think": False,
            "options": {"temperature": 0.1, "num_predict": 550},
        }, timeout=240)
        response.raise_for_status()
        text = response.json().get("response", "").strip()
    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Ollama report generation failed: {type(error).__name__}: {error}") from error
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    if not text:
        raise RuntimeError("Ollama returned empty AI analysis")
    # Do not automatically approve the AI section just because the numbers match.
    report = (
        "# Synthetic Retail AI Business Analysis Report\n\n"
        f"**Report Date:** {datetime.now().date()}\n\n"
        f"**AI Model:** {MODEL_NAME}\n\n"
        "**Data Classification: SYNTHETIC / FICTIONAL DEMO — NOT REAL SALES**\n\n"
        "## Verified Business Metrics\n\n" + metric_text + "\n\n"
        "## AI-Generated Analysis (Review Required)\n\n" + text + "\n\n"
        "---\n\n**Source:** Deterministic synthetic retail product and order CSVs. "
        "Numeric table above is computed by Python; AI prose is unverified and needs human review. "
        "Synthetic results do not establish real-world business causes.\n"
    )
    OUTPUT_FILE.write_text(report, encoding="utf-8")
    print("LOCAL RETAIL AI REPORT GENERATED")
    print("Output:", OUTPUT_FILE.name)
    print("Status: Saved - HUMAN REVIEW REQUIRED; no paid API")


if __name__ == "__main__":
    main()
