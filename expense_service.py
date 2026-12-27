
"""CSV processing and transaction validation."""

import csv
import hashlib

from pathlib import Path
from datetime import datetime

from categories import categorize_transaction
from database import get_connection, get_category_id


REQUIRED_COLUMNS = {
    "transaction_date",
    "description",
    "amount",
    "transaction_type"
}


def calculate_file_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def validate_record(record, line_number):

    for column in REQUIRED_COLUMNS:

        if not record.get(column) or not record[column].strip():

            raise ValueError(
                f"Line {line_number}: Missing {column}"
            )

    date_text = record["transaction_date"].strip()

    try:
        datetime.strptime(date_text, "%Y-%m-%d")

    except ValueError:

        raise ValueError(
            f"Line {line_number}: Invalid date format"
        )

    description = record["description"].strip()

    try:
        amount = float(record["amount"].strip())

    except (ValueError, AttributeError):

        raise ValueError(
            f"Line {line_number}: Amount must be numeric"
        )

    if amount <= 0:

        raise ValueError(
            f"Line {line_number}: Amount must be greater than zero"
        )

    transaction_type = record["transaction_type"].strip().capitalize()

    if transaction_type not in ["Debit", "Credit"]:

        raise ValueError(
            f"Line {line_number}: Invalid transaction type"
        )

    return {
        "transaction_date": date_text,
        "description": description,
        "amount": amount,
        "transaction_type": transaction_type
    }


def process_csv_file(csv_file, logger):

    file_path = Path(csv_file)

    if not file_path.is_absolute():
        file_path = Path(__file__).resolve().parent / file_path

    if not file_path.exists() or not file_path.is_file():

        message = f"Input file not found: {file_path}"

        logger.error(message)

        return {
            "status": "FAILED",
            "message": message
        }

    try:
        file_hash = calculate_file_hash(file_path)

    except OSError as error:

        logger.exception("Unable to read CSV file")

        return {
            "status": "FAILED",
            "message": str(error)
        }

    started_at = datetime.now().isoformat(timespec="seconds")

    with get_connection() as connection:

        duplicate = connection.execute(
            """
            SELECT id
            FROM file_processing_history
            WHERE file_hash = ?
            AND status IN ('COMPLETED', 'PARTIAL')
            AND success_records > 0
            LIMIT 1
            """,
            (file_hash,)
        ).fetchone()

        if duplicate:

            logger.warning("Duplicate file detected")

            return {
                "status": "DUPLICATE",
                "message": (
                    "ERROR: This file has already been processed.\n"
                    f"File: {file_path.name}\n"
                    "Duplicate processing prevented."
                )
            }

        cursor = connection.execute(
            """
            INSERT INTO file_processing_history
            (file_name, file_hash, status, started_at)
            VALUES (?, ?, 'PENDING', ?)
            """,
            (
                file_path.name,
                file_hash,
                started_at
            )
        )

        history_id = cursor.lastrowid

        connection.execute(
            """
            UPDATE file_processing_history
            SET status = 'PROCESSING'
            WHERE id = ?
            """,
            (history_id,)
        )

    total_records = 0
    success_records = 0
    failed_records = 0

    errors = []

    logger.info("CSV processing started: %s", file_path.name)

    try:

        with open(
            file_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as source:

            reader = csv.DictReader(source)

            headers = set(reader.fieldnames or [])

            missing = REQUIRED_COLUMNS - headers

            if missing:

                raise ValueError(
                    "Missing CSV columns: " + ", ".join(sorted(missing))
                )

            with get_connection() as connection:

                for line_number, record in enumerate(reader, start=2):

                    total_records += 1

                    try:

                        transaction = validate_record(
                            record,
                            line_number
                        )

                        category = categorize_transaction(
                            transaction["description"],
                            transaction["transaction_type"]
                        )

                        category_id = get_category_id(
                            connection,
                            category
                        )

                        connection.execute(
                            """
                            INSERT INTO transactions
                            (
                                transaction_date,
                                description,
                                amount,
                                transaction_type,
                                category_id
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                transaction["transaction_date"],
                                transaction["description"],
                                transaction["amount"],
                                transaction["transaction_type"],
                                category_id
                            )
                        )

                        success_records += 1

                    except (ValueError, TypeError, KeyError) as error:

                        failed_records += 1
                        errors.append(str(error))

                        logger.warning(
                            "Invalid record: %s",
                            error
                        )

                    except Exception as error:

                        failed_records += 1

                        errors.append(
                            f"Line {line_number}: {error}"
                        )

                        logger.exception(
                            "Database insertion failed"
                        )

        if total_records == 0 or success_records == 0:

            status = "FAILED"

            if total_records == 0:
                errors.append("CSV contains no transaction records.")

            else:
                errors.append("No valid records found.")

        elif failed_records > 0:

            status = "PARTIAL"

        else:

            status = "COMPLETED"

        completed_at = datetime.now().isoformat(timespec="seconds")

        with get_connection() as connection:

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
                    success_records,
                    failed_records,
                    status,
                    completed_at,
                    "; ".join(errors) if errors else None,
                    history_id
                )
            )

        logger.info(
            "Processing completed: %s",
            status
        )

        return {
            "status": status,
            "total_records": total_records,
            "success_records": success_records,
            "failed_records": failed_records,
            "errors": errors
        }

    except Exception as error:

        logger.exception("File processing failed")

        with get_connection() as connection:

            connection.execute(
                """
                UPDATE file_processing_history

                SET status = 'FAILED',
                    total_records = ?,
                    success_records = ?,
                    failed_records = ?,
                    completed_at = ?,
                    error_message = ?

                WHERE id = ?
                """,
                (
                    total_records,
                    success_records,
                    failed_records,
                    datetime.now().isoformat(timespec="seconds"),
                    str(error),
                    history_id
                )
            )

        return {
            "status": "FAILED",
            "message": str(error),
            "total_records": total_records,
            "success_records": success_records,
            "failed_records": failed_records,
            "errors": errors
        }
