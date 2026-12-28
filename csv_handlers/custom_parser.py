"""Parser for the project's original custom transaction CSV format."""
import csv
from datetime import datetime
from pathlib import Path

REQUIRED = {"transaction_date", "description", "amount", "transaction_type"}


def parse(path):
    transactions = []
    with Path(path).open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, strict=True)
        headers = {h.strip().lower() for h in (reader.fieldnames or [])}
        missing = REQUIRED - headers
        if missing:
            raise ValueError("Custom CSV is missing required columns: " + ", ".join(sorted(missing)))
        for line, row in enumerate(reader, start=2):
            normalized = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            try:
                date = datetime.strptime(normalized["transaction_date"], "%Y-%m-%d").date()
            except (ValueError, KeyError):
                raise ValueError(f"Line {line}: invalid transaction_date; expected YYYY-MM-DD")
            transactions.append({
                "transaction_date": date.isoformat(),
                "description": normalized["description"],
                "amount": normalized["amount"],
                "transaction_type": normalized["transaction_type"].capitalize(),
                "external_transaction_id": None, "utr_no": None, "account": None,
            })
    return transactions
