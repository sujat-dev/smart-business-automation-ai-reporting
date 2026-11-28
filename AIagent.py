
import csv
import json
import os
import re
import sys
import subprocess
from pathlib import Path

import requests
from diagnostics import capture_exception, write_error_report
from retail_analytics import compute_retail_kpis, load_retail_data

# ===========================================
# SMART BUSINESS HYBRID AI AGENT - VERSION 3
# Intent Detection
# Confidence & Clarification
# Execution & Output Validation
# ===========================================

BASE_DIR = Path(__file__).resolve().parent

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL_NAME = "qwen3:0.6b"

TOOLS = {
    "show_metrics": "Display all simulated retail metrics",
    "sales_summary": "Summarize orders, refunds and category sales",
    "stock_alerts": "Show products with low or no stock",
    "generate_report": "Generate local AI retail business report",
    "validate_report": "Validate the AI retail report"
}

# ===========================================
# STEP 1 - INTENT DETECTION
# ===========================================

def detect_intent(request):
    text = " ".join(request.lower().split())

    # Exact tool names
    for tool in TOOLS:
        if text == tool:
            return tool, "EXACT COMMAND"

    # Validation: must refer to a report or
    # its AI-generated analysis.
    validation_pattern = (
        r"\b(validate|validation|verify|"
        r"review|audit|check|inspect)\b"
    )

    report_pattern = (
        r"\b(report|summary|analysis|"
        r"ai output)\b"
    )

    error_pattern = (
        r"\b(errors?|mistakes?|accuracy|"
        r"claims?|hallucinations?)\b"
    )

    has_validation = re.search(
        validation_pattern, text
    )

    has_report = re.search(
        report_pattern, text
    )

    has_errors = re.search(
        error_pattern, text
    )

    if has_report and (
        has_validation or has_errors
    ):
        return "validate_report", "RULE MATCH"

    # Report generation
    generation_pattern = (
        r"\b(generate|create|write|"
        r"prepare|make|build)\b"
    )

    if (
        re.search(generation_pattern, text)
        and has_report
    ):
        return "generate_report", "RULE MATCH"

    # Show / check business data
    data_pattern = (
        r"\b(metrics?|inventory|products?|orders?|sales?|refunds?|"
        r"prices?|pricing|data|stock|revenue|business|kpis?)\b"
    )

    viewing_pattern = (
        r"\b(show|display|list|view|"
        r"check|see|what|give)\b"
    )

    if re.search(viewing_pattern, text) and re.search(r"\b(stock alerts?|out of stock|low stock|reorder|inventory issues?)\b", text):
        return "stock_alerts", "RULE MATCH"

    if re.search(viewing_pattern, text) and re.search(r"\b(sales?|orders?|refunds?|revenue)\b", text):
        return "sales_summary", "RULE MATCH"

    if (re.search(data_pattern, text) and re.search(viewing_pattern, text)):
        return "show_metrics", "RULE MATCH"

    return None, "UNKNOWN"


# ===========================================
# STEP 2 - LOCAL AI FALLBACK
# ===========================================

def ask_local_ai(request):
    system_prompt = """
You select a business automation tool.

Available tools:
show_metrics: display synthetic retail metrics
sales_summary: summarize synthetic sales, refunds and orders
stock_alerts: show synthetic low-stock and out-of-stock products
generate_report: create a local AI retail report
validate_report: check the AI retail report

If the request is unrelated, choose "none".

Return only a JSON object with:
tool: one available tool or "none"
confidence: a number between 0 and 1

Example:
{"tool":"show_metrics","confidence":0.9}

Do not execute tools.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "stream": False,
            "think": False,
            "format": "json",
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": request
                }
            ],
            "options": {
                "temperature": 0,
                "num_predict": 120
            }
        },
        timeout=120
    )

    response.raise_for_status()

    raw = response.json().get(
        "message", {}
    ).get("content", "")

    raw = re.sub(
        r"<think>.*?</think>",
        "",
        raw,
        flags=re.DOTALL
    ).strip()

    try:
        result = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return None, 0.0

    if not isinstance(result, dict):
        return None, 0.0

    tool = result.get("tool")

    try:
        confidence = float(
            result.get("confidence", 0)
        )
    except (ValueError, TypeError):
        confidence = 0.0

    if tool not in TOOLS:
        return None, 0.0

    confidence = max(
        0.0, min(confidence, 1.0)
    )

    return tool, confidence


# ===========================================
# STEP 3 - CLARIFICATION
# ===========================================

def clarify_tool(suggestion=None):
    print("\nCLARIFICATION REQUIRED")

    if suggestion:
        print(
            "AI suggested:",
            suggestion
        )
        print(
            "Please confirm the intended task."
        )
    else:
        print(
            "I could not confidently identify "
            "the requested task."
        )

    print("\nChoose one option:")
    print("1. Show business metrics")
    print("2. Generate AI report")
    print("3. Validate AI report")
    print("4. Sales / refund summary")
    print("5. Stock alerts")
    print("6. Cancel")

    choices = {
        "1": "show_metrics",
        "2": "generate_report",
        "3": "validate_report",
        "4": "sales_summary",
        "5": "stock_alerts",
    }

    choice = input("\nYour choice (1-6): ").strip()

    if choice == "6":
        return None

    return choices.get(choice)


# ===========================================
# STEP 4 - BUSINESS METRICS TOOL
# ===========================================

def show_metrics():
    try:
        products, orders = load_retail_data(BASE_DIR)
        metrics = compute_retail_kpis(products, orders)
    except Exception as error:
        write_error_report("AI Agent / Retail Metrics", error)
        return False, f"Cannot read retail metrics: {type(error).__name__}: {error}"
    print("\nSYNTHETIC RETAIL BUSINESS METRICS")
    print("=" * 46)
    for label, value in metrics.items():
        print(f"{label}: {value}")
    print("\nWARNING: All products and orders are synthetic / fictional.")
    return True, f"{len(metrics)} retail metrics displayed."


def sales_summary():
    try:
        products, orders = load_retail_data(BASE_DIR)
        kpi = compute_retail_kpis(products, orders)
        top_categories = orders.groupby("Category")["Net Sales (USD)"].sum().sort_values(ascending=False).head(5)
    except Exception as error:
        write_error_report("AI Agent / Retail Sales", error)
        return False, f"Retail sales summary failed: {type(error).__name__}"
    print("\nSYNTHETIC ORDERS, SALES AND REFUNDS")
    for key in ("Total Orders", "Completed Orders", "Refunded Orders", "Cancelled Orders",
                "Pending Orders", "Gross Paid Sales (USD)", "Refund Amount (USD)",
                "Net Sales (USD)", "Refund Rate (% of Paid Orders)"):
        print(f"{key}: {kpi[key]}")
    print("\nTop five synthetic categories by net sales:")
    for category, value in top_categories.items():
        print(f"{category}: USD {value:,.2f}")
    return True, "Retail sales/refund summary generated from simulated orders."


def stock_alerts():
    try:
        products, orders = load_retail_data(BASE_DIR)
        kpi = compute_retail_kpis(products, orders)
        low = products.loc[products["Stock Status"].isin(["Low stock", "Out of stock"])]
    except Exception as error:
        write_error_report("AI Agent / Stock Alerts", error)
        return False, f"Stock alert query failed: {type(error).__name__}"
    print("\nSYNTHETIC INVENTORY ALERTS")
    print("Products out of stock:", kpi["Products Out of Stock"])
    print("Products low stock:", kpi["Products Low Stock"])
    print("Sample affected products:")
    for _, row in low.head(12).iterrows():
        print(f"{row['Product ID']}: {row['Product Name']} | {row['Stock Status']} | units={row['Units In Stock']}")
    return True, f"{len(low):,} catalog products flagged for stock attention."


# ===========================================
# STEP 5 - SCRIPT EXECUTION
# ===========================================

def execute_script(filename, output_filename):
    script = BASE_DIR / filename
    output = BASE_DIR / output_filename

    if not script.is_file():
        return False, f"Script missing: {filename}"

    # Capture existing file timestamp.
    before = (
        output.stat().st_mtime_ns
        if output.is_file()
        else None
    )

    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=240,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
            check=False
        )

    except subprocess.TimeoutExpired as error:
        write_error_report(f"AI Agent / {filename}", error)
        return False, "Tool execution timed out."

    if result.stdout:
        print(result.stdout)

    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        write_error_report(
            f"AI Agent / {filename}",
            f"{filename} exited with code {result.returncode}",
            details="STDERR:\n" + (result.stderr or "") +
                    "\nSTDOUT:\n" + (result.stdout or ""),
            exit_code=result.returncode,
        )
        return (
            False,
            f"{filename} failed with exit code "
            f"{result.returncode}"
        )

    if not output.is_file():
        return (
            False,
            f"Expected output missing: {output_filename}"
        )

    after = output.stat().st_mtime_ns

    if before is not None and before == after:
        return (
            False,
            f"Output was not updated: {output_filename}"
        )

    if output.stat().st_size == 0:
        return False, "Output file is empty."

    return True, f"Output verified: {output_filename}"


# ===========================================
# STEP 6 - REPORT GENERATION TOOL
# ===========================================

def generate_report():
    success, message = execute_script(
        "local_ai_report.py",
        "local_ai_business_summary.md"
    )

    if not success:
        return False, message

    report_file = (
        BASE_DIR / "local_ai_business_summary.md"
    )

    content = report_file.read_text(
        encoding="utf-8"
    )

    required_sections = [
        "## Verified Business Metrics",
        "## AI-Generated Analysis",
        "SYNTHETIC / FICTIONAL"
    ]

    for section in required_sections:
        if section not in content:
            return (
                False,
                f"Missing report section: {section}"
            )

    return (
        True,
        "AI report generated and file verified. "
        "Human review still required."
    )


# ===========================================
# STEP 7 - REPORT VALIDATION TOOL
# ===========================================

def validate_report():
    report_file = (
        BASE_DIR / "local_ai_business_summary.md"
    )

    if not report_file.is_file():
        return False, "AI report does not exist."

    success, message = execute_script(
        "validate_ai_report.py",
        "ai_validation_result.txt"
    )

    if not success:
        return False, message

    result_file = (
        BASE_DIR / "ai_validation_result.txt"
    )

    content = result_file.read_text(
        encoding="utf-8"
    )

    metric_match = re.search(
        r"Numerical Metrics Passed:\s*(\d+)/(\d+)",
        content
    )

    status_match = re.search(
        r"(?m)^Status:\s*(.+)$",
        content
    )

    if not metric_match or not status_match:
        return False, "Invalid validation result."

    passed = int(metric_match.group(1))
    status = status_match.group(1).strip()

    expected_checks = int(metric_match.group(2))
    if expected_checks <= 0 or passed != expected_checks:
        return (False, f"Numerical checks failed: {passed}/{expected_checks}")

    if status.startswith("FAILED"):
        return False, f"Validation failed: {status}"

    return (
        True,
        f"Numerical checks: {passed}/{expected_checks}. "
        f"Status: {status}. "
        "Human review required."
    )


# ===========================================
# STEP 8 - APPROVED TOOL REGISTRY
# ===========================================

TOOL_FUNCTIONS = {
    "show_metrics": show_metrics,
    "sales_summary": sales_summary,
    "stock_alerts": stock_alerts,
    "generate_report": generate_report,
    "validate_report": validate_report
}


# ===========================================
# STEP 9 - MAIN AGENT
# ===========================================

def main():
    print("=" * 50)
    print("SMART BUSINESS HYBRID AI AGENT - V3")
    print("=" * 50)

    print("AI Model:", MODEL_NAME)
    print("\nAvailable tools:")

    for name, description in TOOLS.items():
        print(f"- {name}: {description}")

    print("\nType 'exit' to quit.")

    while True:
        try:
            request = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAgent closed.")
            break

        if request.lower() in ("exit", "quit"):
            print("Agent closed.")
            break

        if not request:
            continue

        tool, routing_method = detect_intent(request)

        if tool:
            print("\nIntent detected.")
            print("Method:", routing_method)
            print("Confidence: HIGH (rule match)")

        else:
            print("\nNo exact intent rule matched.")
            print("Checking with Local AI...")

            suggestion = None

            try:
                suggestion, confidence = ask_local_ai(
                    request
                )

                print(
                    "AI confidence estimate:",
                    f"{confidence:.2f}"
                )

                if confidence < 0.85:
                    suggestion = None

            except requests.exceptions.RequestException as error:
                report_path = capture_exception("AI Agent / Ollama intent routing", error)
                print("Local AI unavailable. Using manual clarification.")
                print("Error report:", report_path)

            # Uncertain AI predictions require confirmation.
            tool = clarify_tool(suggestion)

        if tool not in TOOL_FUNCTIONS:
            print("Task cancelled or invalid choice.")
            continue

        print("\nSelected Tool:", tool)
        print("Executing approved tool...")

        try:
            success, message = TOOL_FUNCTIONS[tool]()

            print("\nEXECUTION RESULT")

            if success:
                print("Status: COMPLETED")
            else:
                print("Status: FAILED")

            print("Details:", message)
            if not success:
                report_path = write_error_report(
                    f"AI Agent tool: {tool}", str(message)
                )
                print("Error report:", report_path)

        except Exception as error:
            print("\nStatus: FAILED")
            print("Error:", type(error).__name__, str(error))
            print("Error report:", capture_exception(f"AI Agent tool: {tool}", error))


if __name__ == "__main__":
    main()
