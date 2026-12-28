
"""Parser for the project's original custom transaction CSV format."""

import csv
from datetime import datetime
from pathlib import Path

REQUIRED = {
    "transaction_date",
    "description",
    "amount",
    "transaction_type"
}


def parse_with_errors(path):
    """
    Parse a Custom CSV file while collecting row-level errors.

    Returns:
        transactions: Successfully parsed transaction records.
        errors: Invalid rows with their line numbers.
    """

    transactions = []
    errors = []

    with Path(path).open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, strict=True)

        headers = {
            (h or "").strip().lower()
            for h in (reader.fieldnames or [])
        }

        missing = REQUIRED - headers

        if missing:
            raise ValueError(
                "Custom CSV is missing required columns: "
                + ", ".join(sorted(missing))
            )

        for line, row in enumerate(reader, start=2):
            try:
                if None in row:
                    raise ValueError("Extra columns found")

                normalized = {
                    (k or "").strip().lower(): (v or "").strip()
                    for k, v in row.items()
                }

                date_text = normalized["transaction_date"]

                date = datetime.strptime(
                    date_text, "%Y-%m-%d"
                ).date()

                description = normalized["description"]

                if not description:
                    raise ValueError("Missing description")

                amount = normalized["amount"]

                transaction_type = normalized["transaction_type"].capitalize()

                transactions.append({
                    "transaction_date": date.isoformat(),
                    "description": description,
                    "amount": amount,
                    "transaction_type": transaction_type,
                    "external_transaction_id": None,
                    "utr_no": None,
                    "account": None,
                })

            except (ValueError, KeyError, TypeError) as error:
                errors.append(f"Line {line}: {error}")

    return transactions, errors


def parse(path):
    """
    Backward-compatible parser for Assignment 01.

    Existing CLI behavior is preserved:
    invalid rows still raise an error.
    """

    transactions, errors = parse_with_errors(path)

    if errors:
        raise ValueError(
            "CSV parsing failed:\n" + "\n".join(errors)
        )

    return transactions
