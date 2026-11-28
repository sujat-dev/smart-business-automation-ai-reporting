# Automatic Error Reports — Simple User Guide

## When will a text report be created?

When the full workflow is run using `run_full_workflow.py` or the Streamlit
Dashboard, and a step fails, the system tries to save a troubleshooting file.
The Dashboard AI Agent also saves error reports for failed tools.

**Report location:** `error_reports/latest_error_report.txt`

The `error_reports` directory will be created automatically on the first error.
Each error gets a dated file too. Successful runs do not create a new error.

## How to open it in Windows

Open CMD in the project folder and run:

```cmd
notepad error_reports\latest_error_report.txt
```

Or after a failed dashboard action, use **Download error report**.

## How to ask ChatGPT for help

1. Open the text report.
2. Locate the heading **COPY TO CHATGPT**.
3. Read it to make sure no secret, company data, or personal information remains.
4. Copy it into ChatGPT and ask for the smallest safe fix.

**Never share full API keys, personal tokens, customer records or private URLs.**
The report uses best-effort redaction, not a guarantee.

## Test the reporting system (no real failure required)

```cmd
python diagnostics.py --demo
```

This simulates a missing CSV for training purposes, without deleting any file.
It creates a text report as an example.

## Frequently observed problems

- **Ollama `llama-server binary not found`:** Ollama Runtime/installation needs inspection.
- **Ollama connection refused:** start Ollama and check its local connection.
- **Missing Python module:** run `python -m pip install -r requirements.txt`.
- **CSV missing/wrong columns:** check Python-generated CSV filenames and headers.
- **Windows UnicodeEncodeError:** check UTF-8 console/output encoding.

These are likely causes, not automatically verified root-cause diagnoses.

## Scope

This reporting system does not monitor unrelated Windows applications,
record everything that happens on the PC, or automatically modify Python code.
A process killed abruptly (power loss/Task Manager kill) cannot always create
an error report. Reports are local-only and ignored by Git.
