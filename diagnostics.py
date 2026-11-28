"""Local, privacy-conscious error reporting for Smart Business Portfolio.

The module records observed failures and suggests checks. It does NOT fix code,
modify customer data, send information to an API, or automatically approve reports.
"""
from __future__ import annotations

import os
import re
import sys
import traceback
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT_DIR = ROOT / "error_reports"
LATEST_FILE = REPORT_DIR / "latest_error_report.txt"

# Known public/loopback URLs are safe to show without query parameters.
SAFE_HOSTS = ("127.0.0.1", "localhost")


def redact(text: object) -> str:
    """Best-effort masking of common secret formats and private file paths."""
    value = str(text if text is not None else "")
    value = re.sub(r"(?i)\b(?:sk-[A-Za-z0-9_-]{8,}|AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b", "[REDACTED_API_KEY]", value)
    value = re.sub(r"(?i)\bBearer\s+[^\s\"']+", "Bearer [REDACTED_TOKEN]", value)
    value = re.sub(r"(?i)(\b(?:api[_-]?key|access[_-]?token|upload[_-]?token|password|secret)\b\s*[:=]\s*)([\"']?)([^\s\"',;}]+)", r"\1[REDACTED]", value)
    # Do not show private Google Apps Script deployment IDs or query strings.
    def clean_url(match: re.Match[str]) -> str:
        raw = match.group(0)
        host = re.search(r"^https?://([^/:?#]+)", raw, re.I)
        if host and host.group(1).lower() in SAFE_HOSTS:
            return raw.split("?", 1)[0].split("#", 1)[0]
        return "[REDACTED_URL]"
    value = re.sub(r"https?://[^\s<>\"']+", clean_url, value, flags=re.I)
    value = re.sub(r"(?i)([A-Z]:\\Users\\)[^\\\r\n]+(?=\\)", r"\1[USER]", value)
    # Redact UNIX paths under user homes, preserving useful suffixes.
    value = re.sub(r"/home/[^/\s]+/", "/home/[USER]/", value)
    # Avoid embedding exceptionally long user-controlled output in reports.
    return value


def diagnose(stage: str, details: str, error_type: str = "") -> tuple[str, list[str]]:
    haystack = (stage + "\n" + details + "\n" + error_type).lower()
    if "llama-server binary not found" in haystack or "error starting llama-server" in haystack:
        return ("Ollama runtime component could not be found.", [
            "Quit Ollama and verify its installation from the official Windows installer.",
            "Check Windows Security > Protection history for Ollama files; do not disable antivirus.",
            "In CMD run: ollama run qwen3:0.6b \"Reply with OK\"; then retry the report.",
        ])
    if "11434" in haystack and any(x in haystack for x in ("connection", "refused", "not running", "failed to establish")):
        return ("The local Ollama server may not be running or reachable.", [
            "Start the Ollama application on this computer.",
            "In CMD run: ollama list; then ollama run qwen3:0.6b \"Reply with OK\".",
            "Confirm Ollama is reachable on 127.0.0.1:11434 and retry.",
        ])
    if "500 server error" in haystack or "500 internal server error" in haystack:
        return ("A local AI service reported an internal server error; the exact cause needs its logs.", [
            "Test Ollama directly: ollama run qwen3:0.6b \"Reply with OK\".",
            "Read the full Ollama error; check its installation and available memory.",
            "Retry only after addressing the underlying runtime issue.",
        ])
    if "no module named" in haystack or "modulenotfounderror" in haystack:
        return ("A Python dependency appears to be missing.", [
            "Open CMD in this project folder and run: python -m pip install -r requirements.txt",
            "Check the module name in the error message and ensure the correct Python is used.",
        ])
    if "unicodeencodeerror" in haystack or "charmap" in haystack:
        return ("Windows console output encoding may be incompatible with the text.", [
            "Run Python with UTF-8: set PYTHONIOENCODING=utf-8 && python run_full_workflow.py --mode demo",
            "Use UTF-8 when reading and writing text files.",
        ])
    if any(x in haystack for x in ("filenotfounderror", "file not found", "missing:", "output file missing", "required script not found")):
        return ("A required input, script, or generated output appears to be missing.", [
            "Confirm you are using the correct project folder with all Python scripts and CSV files.",
            "Run: python run_full_workflow.py --mode demo to recreate generated files.",
            "Check the missing filename in the error details before changing any code.",
        ])
    if any(x in haystack for x in ("keyerror", "invalid csv columns", "parsererror", "no data found")):
        return ("The CSV schema or data may not match what the program expects.", [
            "Check retail_products_demo.csv has Product ID, Category, Units In Stock and related columns.",
            "Check retail_orders_demo.csv includes Order ID, Product ID, Order Status and financial columns.",
            "Rerun: python main.py --mode demo, then inspect data_quality_result.txt.",
        ])
    if "permissionerror" in haystack or "access is denied" in haystack:
        return ("The program may lack access to a required file or folder.", [
            "Close applications that have the CSV or report file open and retry.",
            "Check that your project is in a writable folder such as Downloads.",
        ])
    if "timed out" in haystack or "timeout" in haystack:
        return ("A request or task exceeded its allowed execution time.", [
            "Check Ollama availability for AI requests, and local disk speed for CSV processing.",
            "Check whether another application is consuming most of the laptop's memory.",
            "Retry after identifying which step timed out.",
        ])
    return ("The exact root cause is not confirmed by this report.", [
        "Check the failed step, error type, and recent error details below.",
        "Verify relevant input files and run only the failed script from the project folder.",
        "Share the sanitized ChatGPT-ready section with a developer for a targeted fix.",
    ])


def write_error_report(
    stage: str,
    error: BaseException | str,
    *,
    details: str = "",
    exit_code: int | None = None,
    traceback_text: str = "",
) -> Path | None:
    """Write human-readable and ChatGPT-ready reports; never upload them.

    Returns the latest report Path or None if the folder is unwritable.
    """
    try:
        now = datetime.now().astimezone()
        name = "error_" + now.strftime("%Y%m%d_%H%M%S_%f") + ".txt"
        kind = type(error).__name__ if isinstance(error, BaseException) else "ProcessError"
        error_message = str(error)
        safe_stage = redact(stage)[:160]
        safe_message = redact(error_message)[:1500]
        combined = redact(details + ("\n" + traceback_text if traceback_text else ""))
        recent_lines = combined.splitlines()[-65:]
        safe_details = "\n".join(recent_lines)[-5500:] or "(No additional output captured)"
        likely, actions = diagnose(stage, error_message + "\n" + details, kind)
        outcome = (
            "Exit code: " + str(exit_code)
            if exit_code is not None else "Exit code: not available"
        )
        advice = "\n".join(f"{i}. {item}" for i, item in enumerate(actions, 1))
        report = (
            "SMART BUSINESS AUTOMATION - ERROR & TROUBLESHOOTING REPORT\n"
            "===========================================================\n"
            f"Time (local): {now.strftime('%Y-%m-%d %H:%M:%S %z')}\n"
            f"Failed step / where: {safe_stage}\n"
            f"Error type: {redact(kind)}\n"
            f"Error message: {safe_message}\n"
            f"{outcome}\n\n"
            "LIKELY CAUSE (suggestion, not a confirmed diagnosis)\n"
            f"{likely}\n\n"
            "WHAT TO TRY\n"
            f"{advice}\n\n"
            "RECENT TECHNICAL DETAILS (truncated and masked)\n"
            f"{safe_details}\n\n"
            "COPY TO CHATGPT (review for personal data before sharing)\n"
            "--------------------------------------------------------\n"
            "I have a Python + Streamlit + Ollama portfolio project. Please diagnose\n"
            "this error step by step. Do not assume that suggested causes are proven.\n"
            f"Failed step: {safe_stage}\n"
            f"Error type: {redact(kind)}\n"
            f"Error: {safe_message}\n"
            f"{outcome}\n"
            f"Recent output:\n{safe_details}\n"
            "Please explain the probable cause, safe commands to test it, and\n"
            "the smallest code change required if any.\n\n"
            "PRIVACY NOTICE\n"
            "This report applies best-effort masking only. Inspect it before sharing.\n"
            "It remains on your computer, is not sent to ChatGPT automatically,\n"
            "and its suggestions are not guaranteed fixes.\n"
        )
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        (REPORT_DIR / name).write_text(report, encoding="utf-8")
        LATEST_FILE.write_text(report, encoding="utf-8")
        return LATEST_FILE
    except (OSError, UnicodeError) as exc:
        print(f"[Diagnostics] Could not save error report: {type(exc).__name__}", file=sys.stderr)
        return None


def capture_exception(stage: str, error: BaseException) -> Path | None:
    return write_error_report(
        stage, error,
        traceback_text="".join(traceback.format_exception(type(error), error, error.__traceback__)),
    )


def demo_report() -> Path | None:
    return write_error_report(
        "Demo / Retail Sample CSV Check",
        FileNotFoundError("Example: retail_products_demo.csv is missing"),
        details="This is a deliberately simulated error for training; your real CSV was not changed.",
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--demo"]:
        path = demo_report()
        print("DEMO report created:", path or "FAILED")
    else:
        print("Usage: python diagnostics.py --demo")
