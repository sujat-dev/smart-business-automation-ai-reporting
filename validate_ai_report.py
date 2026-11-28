"""Verify all displayed retail metrics against product/order records; flag AI prose.

This is a rule-based safety check, not a factual guarantee or full AI evaluation.
"""
from __future__ import annotations
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from retail_analytics import compute_retail_kpis, load_retail_data

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "local_ai_business_summary.md"
RESULT = ROOT / "ai_validation_result.txt"

# Overclaim keyword indicators; may catch harmless cautions and miss other problems.
CLAIM_FLAGS = {
    "Unsupported real-world performance claim": r"\b(?:real company|real transactions?|actual customers?|actual sales|real business)\b",
    "Unsupported causal explanation": r"\b(?:caused by|due to customer demand|because of marketing|driven by advertising)\b",
    "Unverified market/margin claim": r"\b(?:competitive pricing|profit margins?|market share|guaranteed growth)\b",
    "Unverified customer claim": r"\b(?:customer satisfaction|customer demand|customer loyalty)\b",
}


def validate():
    products, orders = load_retail_data(ROOT)
    expected = compute_retail_kpis(products, orders)
    if not REPORT.is_file():
        raise FileNotFoundError("Local retail AI report missing; run python local_ai_report.py")
    report = REPORT.read_text(encoding="utf-8")
    first = "## Verified Business Metrics"
    second = "## AI-Generated Analysis"
    if first not in report or second not in report:
        raise ValueError("Retail AI report does not contain expected Verified Metrics / AI Analysis sections")
    if "SYNTHETIC / FICTIONAL" not in report:
        raise ValueError("Retail report is missing the mandatory synthetic-data disclaimer")
    verified = report.split(first, 1)[1].split(second, 1)[0]
    ai_text = report.split(second, 1)[1].split("\n---", 1)[0]
    passed, issues = 0, []
    for label, value in expected.items():
        pattern = r"(?m)^\s*-\s*" + re.escape(label) + r":\s*([-+]?\d+(?:\.\d+)?)\s*$"
        m = re.search(pattern, verified)
        if not m:
            issues.append(f"Missing or invalid verified metric: {label}")
            continue
        try:
            actual = Decimal(m.group(1))
            if abs(actual - Decimal(str(value))) <= Decimal("0.01"):
                passed += 1
            else:
                issues.append(f"{label}: calculated {value}; report shows {actual}")
        except InvalidOperation:
            issues.append(f"Bad numeric value: {label}")
    flags = [description + ': ' + ', '.join(sorted({m.group(0) for m in re.finditer(pattern, ai_text, re.I)}))
             for description, pattern in CLAIM_FLAGS.items() if re.search(pattern, ai_text, re.I)]
    if issues:
        status = "FAILED - NUMERICAL ERRORS"
    elif flags:
        status = "REVIEW REQUIRED - SUSPICIOUS CLAIMS"
    else:
        status = "AUTOMATED CHECKS PASSED - HUMAN REVIEW REQUIRED"
    lines = [
        "SYNTHETIC RETAIL AI REPORT VALIDATION - V3",
        "=" * 48,
        f"Numerical Metrics Passed: {passed}/{len(expected)}",
        f"Status: {status}",
        "Data Classification: FICTIONAL / SYNTHETIC DEMO",
        "",
        "NUMERICAL ISSUES:", *(issues or ["None detected"]),
        "", "SUSPICIOUS AI CLAIMS (keyword-based warnings):", *(flags or ["None detected"]),
        "", "IMPORTANT:",
        "All numeric checks compare the labeled verified-metrics block to computed source data.",
        "AI narrative figures and explanations are NOT fully fact-checked.",
        "Keyword warnings may be false positives and can miss unsupported claims.",
        "Never automatically approve AI reports; human review is required.",
    ]
    RESULT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("Saved:", RESULT.name)
    return not issues


if __name__ == "__main__":
    try:
        ok = validate()
    except Exception as error:
        print("AI RETAIL REPORT VALIDATION FAILED:", type(error).__name__, error)
        raise SystemExit(1)
    if not ok:
        raise SystemExit(1)
