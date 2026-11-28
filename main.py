"""Single retail demo pipeline: synthetic data -> data quality -> retail KPI reports.

Run: python main.py --mode demo
This local sample intentionally has no paid API, no scraping, and no Google Sheets upload.
"""
from __future__ import annotations

import argparse
import logging
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
LOGS = BASE / "logs"
LOGS.mkdir(exist_ok=True)
TASKS = [
    ("Synthetic Retail Data Generation", "generate_retail_demo.py"),
    ("Retail Data Cleaning & Normalization", "retail_cleaner.py"),
    ("Retail Data Quality Validation", "retail_quality.py"),
    ("Retail Business Analytics", "retail_report.py"),
]
OUTPUT_FILES = [
    "retail_products_demo.csv", "retail_orders_demo.csv",
    "retail_business_report_demo.csv", "retail_cleaning_result.txt", "data_quality_result.txt",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Smart Business Synthetic Retail Data Automation")
    parser.add_argument("--mode", choices=("demo", "connected"), default="demo")
    args = parser.parse_args()
    if args.mode == "connected":
        parser.error("Connected Google Sheets mode is not implemented for the new retail schema. "
                     "Use --mode demo; see README for limitations.")

    logfile = LOGS / ("retail_automation_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".log")
    logger = logging.getLogger("retail_main")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    for handler in (logging.FileHandler(logfile, encoding="utf-8"), logging.StreamHandler(sys.stdout)):
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    started_at = time.time()
    logger.info("SYNTHETIC RETAIL AUTOMATION STARTED (no real customer transactions)")
    for title, file in TASKS:
        target = BASE / file
        if not target.is_file():
            raise FileNotFoundError("Required pipeline script missing: " + file)
        logger.info("RUNNING: %s", title)
        result = subprocess.run(
            [sys.executable, str(target)], cwd=str(BASE), capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=240,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
        )
        if result.stdout.strip():
            logger.info(result.stdout.strip())
        if result.returncode:
            logger.error(result.stderr.strip() or "Step returned nonzero exit code")
            raise RuntimeError(f"{title} failed; {file} returned code {result.returncode}")
        logger.info("COMPLETED: %s", title)

    for filename in OUTPUT_FILES:
        p = BASE / filename
        if not p.is_file() or p.stat().st_size == 0:
            raise FileNotFoundError("Required retail output missing or empty: " + filename)
        if p.stat().st_mtime < started_at - 3:
            raise RuntimeError("Output file was not updated in this run: " + filename)
        logger.info("VERIFIED: %s", filename)

    logger.info("ALL RETAIL DATA WORKFLOW STEPS COMPLETED")
    logger.info("Log saved: %s", logfile.name)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as error:
        logging.getLogger("retail_main").exception("RETAIL DATA AUTOMATION FAILED")
        print(f"ERROR: {type(error).__name__}: {error}", file=sys.stderr)
        raise SystemExit(1)
