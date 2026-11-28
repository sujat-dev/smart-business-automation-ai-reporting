"""One retail dataset end-to-end: generate -> clean -> quality -> analytics -> local AI -> AI checks."""
from __future__ import annotations
import argparse
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from diagnostics import capture_exception, write_error_report

ROOT = Path(__file__).resolve().parent


def run_step(name, filename, args=()):
    print("\n" + "="*55 + f"\nRUNNING: {name}\n" + "="*55, flush=True)
    path = ROOT / filename
    if not path.is_file():
        problem = FileNotFoundError(f"Required script missing: {filename}")
        print("FAILED. Error report:", write_error_report(name, problem))
        raise SystemExit(1)
    try:
        result = subprocess.run(
            [sys.executable, str(path), *args], cwd=str(ROOT),
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=420, check=False,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print("FAILED. Error report:", capture_exception(name, error))
        raise SystemExit(1)
    if result.stdout:
        print(result.stdout.rstrip(), flush=True)
    if result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr, flush=True)
    if result.returncode:
        record = write_error_report(
            name, f"{filename} exited with code {result.returncode}",
            details="STDERR:\n"+(result.stderr or "(empty)")+"\nSTDOUT:\n"+(result.stdout or "(empty)"),
            exit_code=result.returncode,
        )
        print("FAILED:", name, "\nError report:", record)
        raise SystemExit(1)
    print("COMPLETED:", name, flush=True)


def main():
    parser = argparse.ArgumentParser(description="Retail AI Workflow")
    parser.add_argument("--mode", choices=("demo", "connected"), default="demo")
    args = parser.parse_args()
    if args.mode == "connected":
        parser.error("Google Sheets Connected Mode is not configured for synthetic retail data. Run --mode demo.")
    print("SYNTHETIC RETAIL DATA & AI AUTOMATION\nStarted:", datetime.now())
    run_step("Retail Data Generation, Quality and Analytics", "main.py", ("--mode", "demo"))
    run_step("Local AI Retail Report", "local_ai_report.py")
    run_step("AI Retail Report Validation", "validate_ai_report.py")
    for filename in (
        "retail_products_demo.csv", "retail_orders_demo.csv", "retail_business_report_demo.csv",
        "retail_category_sales_demo.csv", "retail_cleaning_result.txt", "data_quality_result.txt",
        "local_ai_business_summary.md", "ai_validation_result.txt",
    ):
        target = ROOT / filename
        if not target.is_file() or target.stat().st_size == 0:
            record = write_error_report("Retail output verification", FileNotFoundError(filename))
            print("MISSING:", filename, "\nError report:", record)
            raise SystemExit(1)
        print("VERIFIED:", filename)
    validation = (ROOT / "ai_validation_result.txt").read_text(encoding="utf-8")
    print("\nWORKFLOW EXECUTION FINISHED")
    print("Mode: DEMO | Dataset: SYNTHETIC RETAIL")
    print("Data generation, analytics, Ollama AI report, and validation: COMPLETED")
    print("Report approval: HUMAN REVIEW REQUIRED")
    print("Validation:", next((x for x in validation.splitlines() if x.startswith("Status:")), "Unknown"))
    print("No paid API or real sales data used.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, SystemExit):
        raise
    except Exception as error:
        print("FAILED, report:", capture_exception("Full retail workflow", error))
        raise SystemExit(1)
