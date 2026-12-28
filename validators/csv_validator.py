"""Shared validation for normalized transactions."""
from datetime import datetime


def validate_transactions(records):
    if not records:
        raise ValueError("CSV contains no transaction records")
    valid = []
    errors = []
    for index, record in enumerate(records, start=1):
        try:
            description = (record.get("description") or "").strip()
            if not description:
                raise ValueError("missing transaction description")
            date_text = (record.get("transaction_date") or "").strip()
            try:
                dt = datetime.fromisoformat(date_text)
            except ValueError:
                raise ValueError("invalid transaction date")
            amount_text = str(record.get("amount", "")).replace("₹", "").replace(",", "").strip()
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError("amount must be greater than zero")
            kind = (record.get("transaction_type") or "").strip().capitalize()
            if kind not in {"Debit", "Credit"}:
                raise ValueError("transaction type must be Debit or Credit")
            item = dict(record)
            item.update(transaction_date=dt.isoformat(sep=" "), description=description, amount=amount, transaction_type=kind)
            valid.append(item)
        except (ValueError, TypeError) as exc:
            errors.append(f"Record {index}: {exc}")
    if errors:
        raise ValueError("CSV validation failed; no transactions imported:\n" + "\n".join(errors))
    return valid
