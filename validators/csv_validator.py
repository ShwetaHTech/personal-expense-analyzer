"""Shared validation for normalized transactions."""
import math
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


def validate_transactions_partial(records):
    """
    Validate transactions individually.

    Returns:
        valid_records: Transactions that passed validation.
        errors: List of validation errors with record numbers.
    """

    if not records:
        return [], ["CSV contains no transaction records"]

    valid_records = []
    errors = []

    for index, record in enumerate(records, start=1):
        try:
            if not isinstance(record, dict):
                raise ValueError("Invalid transaction record")

            description = str(record.get("description") or "").strip()

            if not description:
                raise ValueError("Missing transaction description")

            date_text = str(
                record.get("transaction_date") or ""
            ).strip()

            try:
                transaction_date = datetime.fromisoformat(date_text)
            except (ValueError, TypeError):
                raise ValueError("Invalid transaction date")

            amount_text = str(
                record.get("amount", "")
            ).replace("₹", "").replace(",", "").strip()

            try:
                amount = float(amount_text)
            except (ValueError, TypeError):
                raise ValueError("Invalid transaction amount")

            if not math.isfinite(amount) or amount <= 0:
                raise ValueError("Amount must be a positive finite number")

            transaction_type = str(
                record.get("transaction_type") or ""
            ).strip().capitalize()

            if transaction_type not in {"Debit", "Credit"}:
                raise ValueError(
                    "Transaction type must be Debit or Credit"
                )

            valid_record = dict(record)

            valid_record["transaction_date"] = (
                transaction_date.isoformat(sep=" ")
            )
            valid_record["description"] = description
            valid_record["amount"] = amount
            valid_record["transaction_type"] = transaction_type

            valid_records.append(valid_record)

        except (ValueError, TypeError, AttributeError) as error:
            errors.append(f"Record {index}: {error}")

    return valid_records, errors
