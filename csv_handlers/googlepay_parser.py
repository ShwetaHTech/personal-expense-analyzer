
"""Parser for the Google Pay statement CSV export."""

import csv
import re
from datetime import datetime
from pathlib import Path


TX_RE = re.compile(
    r"^\s*(\d{1,2} [A-Za-z]{3}, \d{4})\s+"
    r"(Paid to|Received from)\s+(.+?)\s+"
    r"(?:₹|Rs\.?)\s*([\d,]+(?:\.\d{1,2})?)\s*$"
)

TIME_REF_RE = re.compile(
    r"^\s*(\d{1,2}:\d{2}\s*[AP]M)\s+"
    r"UPI reference number:\s*(\d+)\s*$",
    re.I
)


def parse_googlepay_with_errors(path):
    """
    Parse Google Pay CSV and collect individual transaction errors.

    Returns:
        transactions: Successfully parsed transactions.
        errors: Invalid transaction details.
    """

    with Path(path).open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as f:
        rows = list(csv.reader(f, strict=True))

    if not rows or not any(
        any(cell.strip() for cell in row) for row in rows
    ):
        raise ValueError("CSV file is empty")

    lines = [
        row[0].strip()
        for row in rows
        if row and row[0].strip()
    ]

    transactions = []
    errors = []
    i = 0

    while i < len(lines):

        match = TX_RE.match(lines[i])

        if not match:
            i += 1
            continue

        date_text, direction, description, amount = match.groups()

        transaction_line = i + 1

        # Check the second line of the transaction.
        if i + 1 >= len(lines):
            errors.append(
                f"Line {transaction_line}: Missing time/reference row"
            )
            i += 1
            continue

        detail = TIME_REF_RE.match(lines[i + 1])

        if not detail:
            errors.append(
                f"Line {transaction_line}: Invalid time/reference row"
            )

            # Move forward by one line so the next possible
            # transaction is not skipped.
            i += 1
            continue

        time_text, reference = detail.groups()

        try:
            dt = datetime.strptime(
                f"{date_text} {time_text.upper()}",
                "%d %b, %Y %I:%M %p"
            )

            if not description.strip():
                raise ValueError("Missing transaction description")

            transactions.append({
                "transaction_date": dt.isoformat(sep=" "),
                "description": description.strip(),
                "amount": amount.replace(",", ""),
                "transaction_type": (
                    "Debit" if direction == "Paid to" else "Credit"
                ),
                "external_transaction_id": reference,
                "utr_no": reference,
                "account": None,
            })

        except ValueError as error:
            errors.append(
                f"Line {transaction_line}: {error}"
            )

        # Both lines belong to this transaction.
        i += 2

    if not transactions and not errors:
        raise ValueError(
            "Unsupported CSV format: no recognizable "
            "Google Pay transactions found"
        )

    if not transactions and errors:
        errors.insert(
            0,
            "No valid Google Pay transactions found."
        )

    return transactions, errors


def parse(path):
    """
    Backward-compatible parser for Assignment 01.
    """

    transactions, errors = parse_googlepay_with_errors(path)

    if errors:
        raise ValueError(
            "Google Pay CSV parsing failed:\n"
            + "\n".join(errors)
        )

    return transactions
