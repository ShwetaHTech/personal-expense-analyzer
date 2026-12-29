
"""Business logic for processing expense CSV uploads through FastAPI."""

from datetime import datetime
from pathlib import Path

from categories import categorize_transaction
from database import get_connection, get_category_id
from expense_service import calculate_file_hash
from csv_handlers.format_detector import detect_format

from csv_handlers.custom_parser import parse_with_errors
from csv_handlers.phonepe_parser import parse_phonepe_with_errors
from csv_handlers.googlepay_parser import parse_googlepay_with_errors

from validators.csv_validator import validate_transactions_partial


PARSERS = {
    "Custom": parse_with_errors,
    "PhonePe": parse_phonepe_with_errors,
    "Google Pay": parse_googlepay_with_errors,
}


def process_uploaded_csv(file_path, person_name):
    """Parse, validate and store valid transactions from an uploaded CSV."""

    file_path = Path(file_path)
    person_name = (person_name or "").strip()

    if not person_name:
        raise ValueError("Person name is required.")

    if not file_path.exists() or not file_path.is_file():
        raise ValueError("Uploaded file could not be found.")

    file_hash = calculate_file_hash(file_path)
    source = detect_format(file_path)

    parser = PARSERS[source]
    parsed_records, parsing_errors = parser(file_path)

    valid_records, validation_errors = validate_transactions_partial(
        parsed_records
    )

    errors = parsing_errors + validation_errors

    total_records = len(parsed_records) + len(parsing_errors)
    failed_records = len(errors)

    started_at = datetime.now().isoformat(timespec="seconds")

    # CASE 1: No valid transactions
    if not valid_records:

        if not errors:
            errors.append("No valid transaction records found.")
            failed_records = 1

        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO file_processing_history
                (
                    file_name,
                    file_hash,
                    total_records,
                    success_records,
                    failed_records,
                    status,
                    started_at,
                    completed_at,
                    error_message,
                    person_name,
                    source
                )
                VALUES (?, ?, ?, 0, ?, 'FAILED', ?, ?, ?, ?, ?)
                """,
                (
                    file_path.name,
                    file_hash,
                    total_records,
                    failed_records,
                    started_at,
                    datetime.now().isoformat(timespec="seconds"),
                    "\n".join(errors),
                    person_name,
                    source,
                ),
            )

        return {
            "status": "FAILED",
            "source": source,
            "total_records": total_records,
            "success_records": 0,
            "duplicate_records": 0,
            "failed_records": failed_records,
            "errors": errors,
        }

    # CASE 2: At least one valid transaction exists

    with get_connection() as connection:

        duplicate_file = connection.execute(
            """
            SELECT id
            FROM file_processing_history
            WHERE file_hash = ?
              AND person_name = ?
              AND source = ?
              AND status IN ('COMPLETED', 'PARTIAL', 'DUPLICATE')
              AND success_records > 0
            LIMIT 1
            """,
            (file_hash, person_name, source),
        ).fetchone()

        if duplicate_file:
            return {
                "status": "DUPLICATE",
                "source": source,
                "message": "This file has already been processed.",
            }

        history = connection.execute(
            """
            INSERT INTO file_processing_history
            (
                file_name,
                file_hash,
                status,
                started_at,
                person_name,
                source
            )
            VALUES (?, ?, 'PROCESSING', ?, ?, ?)
            """,
            (
                file_path.name,
                file_hash,
                started_at,
                person_name,
                source,
            ),
        )

        history_id = history.lastrowid

        inserted = 0
        duplicates = 0

        for transaction in valid_records:

            exists = None

            if transaction.get("external_transaction_id"):
                exists = connection.execute(
                    """
                    SELECT id
                    FROM transactions
                    WHERE person_name = ?
                      AND source = ?
                      AND external_transaction_id = ?
                    """,
                    (
                        person_name,
                        source,
                        transaction["external_transaction_id"],
                    ),
                ).fetchone()

            if not exists and transaction.get("utr_no"):
                exists = connection.execute(
                    """
                    SELECT id
                    FROM transactions
                    WHERE person_name = ? AND utr_no = ?
                    """,
                    (person_name, transaction["utr_no"]),
                ).fetchone()

            if exists:
                duplicates += 1
                continue

            category = categorize_transaction(
                transaction["description"],
                transaction["transaction_type"],
            )

            category_id = get_category_id(connection, category)

            connection.execute(
                """
                INSERT INTO transactions
                (
                    transaction_date,
                    description,
                    amount,
                    transaction_type,
                    category_id,
                    person_name,
                    source,
                    external_transaction_id,
                    utr_no,
                    account
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    transaction["transaction_date"],
                    transaction["description"],
                    transaction["amount"],
                    transaction["transaction_type"],
                    category_id,
                    person_name,
                    source,
                    transaction.get("external_transaction_id"),
                    transaction.get("utr_no"),
                    transaction.get("account"),
                ),
            )

            inserted += 1

        # Determine processing status
        if inserted == 0 and duplicates:
            status = "DUPLICATE"
        elif failed_records > 0 or duplicates > 0:
            status = "PARTIAL"
        else:
            status = "COMPLETED"

        connection.execute(
            """
            UPDATE file_processing_history
            SET total_records = ?,
                success_records = ?,
                failed_records = ?,
                status = ?,
                completed_at = ?,
                error_message = ?
            WHERE id = ?
            """,
            (
                total_records,
                inserted,
                failed_records,
                status,
                datetime.now().isoformat(timespec="seconds"),
                "\n".join(errors) if errors else (
                    f"Skipped {duplicates} duplicate transaction(s)"
                    if duplicates else None
                ),
                history_id,
            ),
        )

    return {
        "status": status,
        "source": source,
        "total_records": total_records,
        "success_records": inserted,
        "duplicate_records": duplicates,
        "failed_records": failed_records,
        "errors": errors,
    }
