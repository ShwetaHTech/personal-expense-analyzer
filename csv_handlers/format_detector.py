"""Identify supported CSV layouts from their actual structure/headers."""
import csv
from pathlib import Path


def detect_format(path):
    with Path(path).open("r", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, strict=True))
    if not rows or not any(any(c.strip() for c in row) for row in rows):
        raise ValueError("CSV file is empty")
    headers = {(c or "").strip().lower() for c in rows[0]}
    custom = {"transaction_date", "description", "amount", "transaction_type"}
    phonepe = {"date", "time", "transaction details", "type", "amount (inr)", "transaction id", "utr no", "account"}
    if custom.issubset(headers):
        return "Custom"
    if phonepe.issubset(headers):
        return "PhonePe"
    if "transaction_date" in headers or "transaction_type" in headers:
        missing = custom - headers
        raise ValueError("Custom CSV is missing required columns: " + ", ".join(sorted(missing)))
    if {"date", "time", "transaction details", "type"}.intersection(headers):
        missing = phonepe - headers
        raise ValueError("PhonePe CSV is missing required columns: " + ", ".join(sorted(missing)))
    # The supplied Google Pay export is a single-column statement, not a header-row CSV.
    first_cells = [r[0].strip() for r in rows if r and r[0].strip()]
    if any("Transaction statement" in x for x in first_cells[:5]) and any("Date & time" in x for x in first_cells):
        return "Google Pay"
    raise ValueError("Unsupported CSV format. Please provide a valid PhonePe, Google Pay or supported custom transaction CSV file.")
