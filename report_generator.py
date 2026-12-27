
"""Generate expense reports."""

import csv

from pathlib import Path
from datetime import datetime

from database import (
    get_connection,
    get_latest_transaction_month
)


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"


def generate_reports(month=None, logger=None):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with get_connection() as connection:

        if month is None:
            month = get_latest_transaction_month()

        if not month:

            if logger:
                logger.warning("No transactions available")

            return []

        try:
            datetime.strptime(month, "%Y-%m")

        except ValueError:

            raise ValueError(
                "Month must be in YYYY-MM format"
            )

        transactions = connection.execute(
            """
            SELECT
                t.transaction_date,
                t.description,
                t.amount,
                t.transaction_type,
                c.category_name AS category

            FROM transactions t

            JOIN categories c
            ON t.category_id = c.id

            WHERE substr(t.transaction_date, 1, 7) = ?

            ORDER BY t.transaction_date, t.id
            """,
            (month,)
        ).fetchall()

        if not transactions:

            if logger:
                logger.warning("No records found for %s", month)

            return []

        summary = connection.execute(
            """
            SELECT
                c.category_name AS category,
                SUM(t.amount) AS total_amount,
                COUNT(*) AS transaction_count

            FROM transactions t

            JOIN categories c
            ON t.category_id = c.id

            WHERE substr(t.transaction_date, 1, 7) = ?
            AND t.transaction_type = 'Debit'

            GROUP BY c.category_name

            ORDER BY total_amount DESC
            """,
            (month,)
        ).fetchall()

    summary_file = OUTPUT_DIR / "expense_summary.csv"

    detailed_file = OUTPUT_DIR / "detailed_transactions.csv"

    report_file = OUTPUT_DIR / "monthly_report.txt"

    # Generate category summary CSV

    with open(
        summary_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Category",
            "Total_Amount",
            "Transaction_Count"
        ])

        for row in summary:

            writer.writerow([
                row["category"],
                f'{row["total_amount"]:.2f}',
                row["transaction_count"]
            ])

    # Generate detailed transaction CSV

    with open(
        detailed_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "transaction_date",
            "description",
            "amount",
            "transaction_type",
            "category"
        ])

        for row in transactions:

            writer.writerow([
                row["transaction_date"],
                row["description"],
                f'{row["amount"]:.2f}',
                row["transaction_type"],
                row["category"]
            ])

    # Calculate totals

    total_income = sum(
        row["amount"]
        for row in transactions
        if row["transaction_type"] == "Credit"
    )

    total_expenses = sum(
        row["amount"]
        for row in transactions
        if row["transaction_type"] == "Debit"
    )

    net_balance = total_income - total_expenses

    total_transactions = len(transactions)

    highest_category = (
        summary[0]["category"] if summary else "None"
    )

    month_name = datetime.strptime(
        month, "%Y-%m"
    ).strftime("%B %Y").upper()

    # Prepare monthly TXT report

    lines = [
        "=" * 40,
        "         PERSONAL EXPENSE ANALYZER",
        f"               {month_name}",
        "=" * 40,

        f"TOTAL TRANSACTIONS : {total_transactions}",
        f"TOTAL INCOME       : Rs. {total_income:,.2f}",
        f"TOTAL EXPENSES     : Rs. {total_expenses:,.2f}",
        f"NET BALANCE        : Rs. {net_balance:,.2f}",

        "-" * 40,
        "CATEGORY-WISE EXPENSE SUMMARY",
        "-" * 40
    ]

    for row in summary:

        lines.append(
            f'{row["category"]:<18} '
            f'Rs. {row["total_amount"]:>10,.2f}'
        )

    lines.extend([
        "-" * 40,
        f"HIGHEST EXPENSE CATEGORY: {highest_category}",
        "-" * 40,
        "Report generated successfully."
    ])

    with open(
        report_file,
        "w",
        encoding="utf-8"
    ) as file:

        file.write("\n".join(lines) + "\n")

    if logger:
        logger.info("Monthly reports generated successfully")

    return [
        str(summary_file),
        str(detailed_file),
        str(report_file)
    ]
