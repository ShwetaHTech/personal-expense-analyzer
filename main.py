"""Command-line entry point for Personal Expense Analyzer."""
import argparse
import logging
from database import initialize_database
from expense_service import process_csv_file
from logger_config import setup_logger
from report_generator import generate_reports


def main():
    parser = argparse.ArgumentParser(description="Personal Expense Analyzer")
    parser.add_argument("csv_file", help="Path to a supported transaction CSV file")
    parser.add_argument("--person", required=True, help="Person who owns these transactions")
    parser.add_argument("--month", help="Report month in YYYY-MM format")
    args = parser.parse_args()
    logger = setup_logger()
    logger.info("Application started for %s", args.person)
    try:
        initialize_database()
        result = process_csv_file(args.csv_file, logger, args.person)
        print("\nPERSONAL EXPENSE ANALYZER")
        print("=" * 35)
        print("Person:", args.person)
        if result["status"] == "FAILED":
            print("Import failed:", result.get("message", "Unknown error"))
            return 1
        if result["status"] == "DUPLICATE":
            print(result["message"])
        else:
            print("Source:", result["source"])
            print("Processing Status:", result["status"])
            print("Total Records:", result["total_records"])
            print("Imported Records:", result["success_records"])
            print("Duplicate Records Skipped:", result.get("duplicate_records", 0))
        if result["status"] in ("COMPLETED", "DUPLICATE"):
            reports = generate_reports(args.month, logger, args.person)
            if reports:
                print("\nReports generated successfully:")
                for report in reports:
                    print("-", report)
            else:
                print("No transactions available for this person/month report.")
        return 0
    except (ValueError, OSError) as exc:
        logger.warning("Application stopped: %s", exc)
        print("Error:", exc)
        return 1
    except Exception:
        logger.exception("Unexpected application error")
        print("An unexpected error occurred. Check logs/application.log")
        return 1
    finally:
        logger.info("Application finished")


if __name__ == "__main__":
    raise SystemExit(main())
