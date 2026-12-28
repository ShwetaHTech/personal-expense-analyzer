
"""Parser for old and new PhonePe transaction CSV exports."""

import csv
from datetime import datetime
from pathlib import Path


COLUMN_ALIASES = {
    "date": {"date"},
    "time": {"time"},
    "transaction details": {"transaction details"},
    "type": {"type", "transaction type"},
    "amount": {"amount", "amount (inr)"},
    "transaction id": {"transaction id"},
    "utr": {"utr", "utr no"},
    "account": {"account", "credit/debit instrument"},
}


def normalize(value):
    return " ".join((value or "").strip().lower().split())


def parse(path):
    transactions = []

    with Path(path).open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as f:
        reader = csv.reader(f, strict=True)
        rows = list(reader)

    header_index = None
    column_map = {}

    required_columns = {
        "date",
        "time",
        "transaction details",
        "type",
        "amount",
    }

    # Find the actual header row.
    for index, row in enumerate(rows):
        headers = [normalize(h) for h in row]
        detected = {}

        for field, aliases in COLUMN_ALIASES.items():
            for position, header in enumerate(headers):
                if header in aliases:
                    detected[field] = position
                    break

        if required_columns.issubset(detected):
            header_index = index
            column_map = detected
            break

    if header_index is None:
        raise ValueError("Unsupported PhonePe CSV format.")

    # Process transaction rows.
    for line, row in enumerate(
        rows[header_index + 1:],
        start=header_index + 2
    ):

        if not row or not any(
            (value or "").strip() for value in row
        ):
            continue

        def get_value(field):
            position = column_map.get(field)

            if position is None or position >= len(row):
                return ""

            return (row[position] or "").strip()

        date_value = get_value("date")
        time_value = get_value("time")
        description = get_value("transaction details")
        kind = get_value("type").upper()
        amount = get_value("amount")
        transaction_id = get_value("transaction id")

        # Skip disclaimer and footer rows.
        if not transaction_id and not kind and not amount:
            continue

        # Validate actual transaction rows.
        if not date_value:
            raise ValueError(
                f"Line {line}: Transaction date is missing."
            )

        try:
            dt = datetime.strptime(
                f"{date_value} {time_value}",
                "%b %d, %Y %I:%M %p"
            )
        except ValueError:
            raise ValueError(
                f"Line {line}: Invalid PhonePe date/time."
            )

        if kind not in {"CREDIT", "DEBIT"}:
            raise ValueError(
                f"Line {line}: PhonePe transaction type "
                "must be CREDIT or DEBIT."
            )

        if not description or not amount:
            raise ValueError(
                f"Line {line}: Missing transaction description or amount."
            )

        transactions.append({
            "transaction_date": dt.isoformat(sep=" "),
            "description": description,
            "amount": amount,
            "transaction_type": (
                "Credit" if kind == "CREDIT" else "Debit"
            ),
            "external_transaction_id": transaction_id or None,
            "utr_no": get_value("utr") or None,
            "account": get_value("account") or None,
        })

    if not transactions:
        raise ValueError(
            "No valid PhonePe transactions found in the CSV file."
        )

    return transactions
