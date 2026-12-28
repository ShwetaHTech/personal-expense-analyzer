"""Format detection, validation, duplicate protection and CSV importing."""
import hashlib
from datetime import datetime
from pathlib import Path

from categories import categorize_transaction
from database import get_connection, get_category_id
from csv_handlers.format_detector import detect_format
from csv_handlers.custom_parser import parse as parse_custom
from csv_handlers.phonepe_parser import parse as parse_phonepe
from csv_handlers.googlepay_parser import parse as parse_googlepay
from validators.csv_validator import validate_transactions

PARSERS = {"Custom": parse_custom, "PhonePe": parse_phonepe, "Google Pay": parse_googlepay}


def calculate_file_hash(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as source:
        for chunk in iter(lambda: source.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def process_csv_file(csv_file, logger, person_name):
    person_name = (person_name or "").strip()
    if not person_name:
        return {"status": "FAILED", "message": "Person name is required. Use --person \"Name\"."}
    file_path = Path(csv_file)
    if not file_path.is_absolute():
        file_path = Path(__file__).resolve().parent / file_path
    if not file_path.exists() or not file_path.is_file():
        message = f"Input file not found: {file_path}"
        logger.error(message)
        return {"status": "FAILED", "message": message}
    try:
        file_hash = calculate_file_hash(file_path)
        source = detect_format(file_path)
        parsed = PARSERS[source](file_path)
        transactions = validate_transactions(parsed)
    except (OSError, UnicodeError, ValueError) as exc:
        logger.warning("CSV import rejected: %s", exc)
        return {"status": "FAILED", "message": str(exc)}
    except Exception as exc:
        logger.exception("Unable to parse CSV")
        return {"status": "FAILED", "message": f"Unable to read CSV: {exc}"}

    started = datetime.now().isoformat(timespec="seconds")
    with get_connection() as connection:
        duplicate_file = connection.execute("""
            SELECT id FROM file_processing_history
            WHERE file_hash=? AND person_name=? AND source=?
              AND status IN ('COMPLETED','PARTIAL','DUPLICATE') AND success_records>0
            LIMIT 1
        """, (file_hash, person_name, source)).fetchone()
        if duplicate_file:
            return {"status": "DUPLICATE", "message": f"This {source} file has already been imported for {person_name}.", "person_name": person_name, "source": source}
        history = connection.execute("""
            INSERT INTO file_processing_history
            (file_name,file_hash,status,started_at,person_name,source)
            VALUES (?,?, 'PROCESSING',?,?,?)
        """, (file_path.name, file_hash, started, person_name, source))
        history_id = history.lastrowid

        inserted = 0
        duplicates = 0
        for tx in transactions:
            # IDs are authoritative; UTR additionally catches the same bank transaction
            # imported from a different payment app. No fuzzy amount/date matching.
            exists = None
            if tx.get("external_transaction_id"):
                exists = connection.execute("""
                    SELECT id FROM transactions
                    WHERE person_name=? AND source=? AND external_transaction_id=?
                """, (person_name, source, tx["external_transaction_id"])).fetchone()
            if not exists and tx.get("utr_no"):
                exists = connection.execute("""
                    SELECT id FROM transactions WHERE person_name=? AND utr_no=?
                """, (person_name, tx["utr_no"])).fetchone()
            if exists:
                duplicates += 1
                continue
            category = categorize_transaction(tx["description"], tx["transaction_type"])
            category_id = get_category_id(connection, category)
            connection.execute("""
                INSERT INTO transactions
                (transaction_date,description,amount,transaction_type,category_id,
                 person_name,source,external_transaction_id,utr_no,account)
                VALUES (?,?,?,?,?,?,?,?,?,?)
            """, (tx["transaction_date"], tx["description"], tx["amount"], tx["transaction_type"], category_id,
                  person_name, source, tx.get("external_transaction_id"), tx.get("utr_no"), tx.get("account")))
            inserted += 1
        status = "DUPLICATE" if inserted == 0 and duplicates else "COMPLETED"
        connection.execute("""
            UPDATE file_processing_history
            SET total_records=?, success_records=?, failed_records=0, status=?, completed_at=?, error_message=?
            WHERE id=?
        """, (len(transactions), inserted, status, datetime.now().isoformat(timespec="seconds"),
              f"Skipped {duplicates} duplicate transaction(s)" if duplicates else None, history_id))
    logger.info("%s import for %s: inserted=%s duplicates=%s", source, person_name, inserted, duplicates)
    return {"status": status, "person_name": person_name, "source": source,
            "total_records": len(transactions), "success_records": inserted,
            "duplicate_records": duplicates, "failed_records": 0, "errors": []}
