"""Parser for the Google Pay statement CSV export (one-column, multi-line layout)."""
import csv
import re
from datetime import datetime
from pathlib import Path

TX_RE = re.compile(r"^\s*(\d{1,2} [A-Za-z]{3}, \d{4})\s+(Paid to|Received from)\s+(.+?)\s+₹\s*([\d,]+(?:\.\d{1,2})?)\s*$")
TIME_REF_RE = re.compile(r"^\s*(\d{1,2}:\d{2}\s*[AP]M)\s+UPI reference number:\s*(\d+)\s*$", re.I)


def parse(path):
    with Path(path).open("r", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, strict=True))
    if not rows or not any(any(cell.strip() for cell in row) for row in rows):
        raise ValueError("CSV file is empty")
    lines = [row[0].strip() for row in rows if row and row[0].strip()]
    transactions = []
    i = 0
    while i < len(lines):
        match = TX_RE.match(lines[i])
        if not match:
            i += 1
            continue
        date_text, direction, description, amount = match.groups()
        if i + 1 >= len(lines):
            raise ValueError(f"Google Pay transaction on line {i + 1} is missing its time/reference row")
        detail = TIME_REF_RE.match(lines[i + 1])
        if not detail:
            raise ValueError(f"Google Pay transaction on line {i + 1} has an invalid time/reference row")
        time_text, reference = detail.groups()
        try:
            dt = datetime.strptime(f"{date_text} {time_text.upper()}", "%d %b, %Y %I:%M %p")
        except ValueError:
            raise ValueError(f"Google Pay transaction on line {i + 1} has an invalid date/time")
        transactions.append({
            "transaction_date": dt.isoformat(sep=" "),
            "description": description.strip(),
            "amount": amount.replace(",", ""),
            "transaction_type": "Debit" if direction == "Paid to" else "Credit",
            "external_transaction_id": reference,
            "utr_no": reference,
            "account": None,
        })
        i += 2
    if not transactions:
        raise ValueError("Unsupported CSV format: no recognizable Google Pay transactions found")
    return transactions
