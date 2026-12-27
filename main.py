
"""Main application."""

import argparse

from database import initialize_database
from expense_service import process_csv_file
from logger_config import setup_logger
from report_generator import generate_reports


def main():

    parser = argparse.ArgumentParser(
        description="Personal Expense Analyzer"
    )

    parser.add_argument(
        "csv_file",
        nargs="?",
        default="data/transactions.csv",
        help="Path to transaction CSV file"
    )

    parser.add_argument(
        "--month",
        help="Report month in YYYY-MM format"
    )

    args = parser.parse_args()

    logger = setup_logger()

    logger.info("Application started")

    try:

        # Initialize database

        initialize_database()

        logger.info("Database initialized successfully")

        # Process CSV file

        result = process_csv_file(
            args.csv_file,
            logger
        )

        print("\nPERSONAL EXPENSE ANALYZER")
        print("=" * 35)

        if result["status"] == "DUPLICATE":

            print(result["message"])

        elif result["status"] == "FAILED":

            print("Import failed:", result.get("message"))

        else:

            print("Processing Status:", result["status"])

            print("Total Records:", result["total_records"])

            print("Successful Records:", result["success_records"])

            print("Failed Records:", result["failed_records"])

            if result.get("errors"):

                print("\nInvalid Records:")

                for error in result["errors"]:
                    print("-", error)

        # Generate reports

        if result["status"] in (
            "COMPLETED",
            "PARTIAL",
            "DUPLICATE"
        ):

            reports = generate_reports(
                args.month,
                logger
            )

            if reports:

                print("\nReports generated successfully!")

                for report in reports:
                    print("-", report)

            else:

                print("No transactions available for reports.")

    except Exception:

        logger.exception("Unexpected application error")

        print(
            "An unexpected error occurred. "
            "Check logs/application.log"
        )

    finally:

        logger.info("Application finished")


if __name__ == "__main__":

    main()
