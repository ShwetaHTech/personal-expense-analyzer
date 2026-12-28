"""Parser for the tabular PhonePe transaction CSV export."""
import csv
from datetime import datetime
from pathlib import Path

REQUIRED = {"date", "time", "transaction details", "type", "amount (inr)", "transaction id", "utr no", "account"}


def parse(path):
    transactions = []
    with Path(path).open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, strict=True)
        headers = {(h or "").strip().lower() for h in (reader.fieldnames or [])}
        missing = REQUIRED - headers
        if missing:
            raise ValueError("PhonePe CSV is missing required columns: " + ", ".join(sorted(missing)))
        for line, row in enumerate(reader, start=2):
            r = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            try:
                dt = datetime.strptime(f"{r['date']} {r['time']}", "%b %d, %Y %I:%M %p")
            except ValueError:
                raise ValueError(f"Line {line}: invalid PhonePe date/time; expected 'Dec 22, 2026' and '04:27 pm'")
            kind = r["type"].upper()
            if kind not in {"CREDIT", "DEBIT"}:
                raise ValueError(f"Line {line}: PhonePe Type must be CREDIT or DEBIT")
            transactions.append({
                "transaction_date": dt.isoformat(sep=" "),
                "description": r["transaction details"],
                "amount": r["amount (inr)"],
                "transaction_type": "Credit" if kind == "CREDIT" else "Debit",
                "external_transaction_id": r["transaction id"] or None,
                "utr_no": r["utr no"] or None,
                "account": r["account"] or None,
            })
    return transactions
