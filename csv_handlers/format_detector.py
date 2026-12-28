
"""Identify supported CSV layouts from their actual structure/headers."""

import csv
from pathlib import Path


def normalize(value):
    return " ".join((value or "").strip().lower().split())


def detect_format(path):

    with Path(path).open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as f:
        rows = list(csv.reader(f, strict=True))

    if not rows or not any(
        any((c or "").strip() for c in row)
        for row in rows
    ):
        raise ValueError("CSV file is empty")

    custom = {
        "transaction_date",
        "description",
        "amount",
        "transaction_type"
    }

    phonepe_aliases = {
        "date": {"date"},
        "time": {"time"},
        "transaction details": {"transaction details"},
        "type": {"type", "transaction type"},
        "amount": {"amount", "amount (inr)"},
        "transaction id": {"transaction id"},
        "utr": {"utr", "utr no"},
        "account": {"account", "credit/debit instrument"},
    }

    required_phonepe = {
        "date",
        "time",
        "transaction details",
        "type",
        "amount",
    }

    # Check all rows because PhonePe may have introductory rows.
    for row in rows:

        headers = {normalize(c) for c in row}

        # Custom CSV detection
        if custom.issubset(headers):
            return "Custom"

        detected = set()

        for field, aliases in phonepe_aliases.items():
            if headers.intersection(aliases):
                detected.add(field)

        if required_phonepe.issubset(detected):
            return "PhonePe"

    # Google Pay statement detection
    first_cells = [
        r[0].strip()
        for r in rows
        if r and r[0].strip()
    ]

    if (
        any("Transaction statement" in x for x in first_cells[:5])
        and any("Date & time" in x for x in first_cells)
    ):
        return "Google Pay"

    # Identify incomplete custom CSV
    all_headers = {
        normalize(c)
        for row in rows
        for c in row
    }

    if (
        "transaction_date" in all_headers
        or "transaction_type" in all_headers
    ):
        missing = custom - all_headers
        raise ValueError(
            "Custom CSV is missing required columns: "
            + ", ".join(sorted(missing))
        )

    raise ValueError(
        "Unsupported CSV format. Please provide a valid "
        "PhonePe, Google Pay or supported custom transaction CSV file."
    )
