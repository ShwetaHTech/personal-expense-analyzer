"""Generate person-specific monthly expense reports."""
import csv
from pathlib import Path
from datetime import datetime
from database import get_connection, get_latest_transaction_month

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"


def generate_reports(month=None, logger=None, person_name=None):
    person_name = (person_name or "").strip()
    if not person_name:
        raise ValueError("Person name is required to generate person-specific reports")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection() as connection:
        if month is None:
            month = get_latest_transaction_month(person_name)
        if not month:
            if logger:
                logger.warning("No transactions available for %s", person_name)
            return []
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            raise ValueError("Month must be in YYYY-MM format")
        transactions = connection.execute("""
            SELECT t.transaction_date,t.description,t.amount,t.transaction_type,
                   t.source,t.person_name,c.category_name AS category
            FROM transactions t JOIN categories c ON t.category_id=c.id
            WHERE substr(t.transaction_date,1,7)=? AND t.person_name=?
            ORDER BY t.transaction_date,t.id
        """, (month, person_name)).fetchall()
        category_summary = connection.execute("""
            SELECT c.category_name AS category,SUM(t.amount) AS total_amount,COUNT(*) AS transaction_count
            FROM transactions t JOIN categories c ON t.category_id=c.id
            WHERE substr(t.transaction_date,1,7)=? AND t.person_name=? AND t.transaction_type='Debit'
            GROUP BY c.category_name ORDER BY total_amount DESC
        """, (month, person_name)).fetchall()
        source_summary = connection.execute("""
            SELECT source,transaction_type,SUM(amount) AS total_amount,COUNT(*) AS transaction_count
            FROM transactions WHERE substr(transaction_date,1,7)=? AND person_name=?
            GROUP BY source,transaction_type ORDER BY source,transaction_type
        """, (month, person_name)).fetchall()
    if not transactions:
        if logger:
            logger.warning("No records found for %s in %s", person_name, month)
        return []

    safe_person = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in person_name)
    summary_file = OUTPUT_DIR / f"{safe_person}_{month}_expense_summary.csv"
    detailed_file = OUTPUT_DIR / f"{safe_person}_{month}_detailed_transactions.csv"
    report_file = OUTPUT_DIR / f"{safe_person}_{month}_monthly_report.txt"

    with summary_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Person", "Category", "Total_Amount_INR", "Transaction_Count"])
        for row in category_summary:
            writer.writerow([person_name, row["category"], f'{row["total_amount"]:.2f}', row["transaction_count"]])
    with detailed_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["person_name", "source", "transaction_date", "description", "amount", "transaction_type", "category"])
        for row in transactions:
            writer.writerow([row["person_name"], row["source"], row["transaction_date"], row["description"], f'{row["amount"]:.2f}', row["transaction_type"], row["category"]])

    income = sum(r["amount"] for r in transactions if r["transaction_type"] == "Credit")
    expenses = sum(r["amount"] for r in transactions if r["transaction_type"] == "Debit")
    month_label = datetime.strptime(month, "%Y-%m").strftime("%B %Y").upper()
    lines = ["=" * 48, "PERSONAL EXPENSE ANALYZER", f"PERSON: {person_name}", f"MONTH: {month_label}", "=" * 48,
             f"TOTAL TRANSACTIONS : {len(transactions)}", f"TOTAL INCOME       : Rs. {income:,.2f}",
             f"TOTAL EXPENSES     : Rs. {expenses:,.2f}", f"NET BALANCE        : Rs. {income-expenses:,.2f}",
             "", "PAYMENT SOURCE SUMMARY", "-" * 48]
    for row in source_summary:
        lines.append(f'{row["source"]:<16} {row["transaction_type"]:<8} Rs. {row["total_amount"]:>12,.2f} ({row["transaction_count"]} transactions)')
    lines.extend(["", "CATEGORY-WISE EXPENSE SUMMARY", "-" * 48])
    for row in category_summary:
        lines.append(f'{row["category"]:<20} Rs. {row["total_amount"]:>12,.2f} ({row["transaction_count"]})')
    lines.extend(["-" * 48, "Report generated successfully."])
    report_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if logger:
        logger.info("Reports generated for %s, %s", person_name, month)
    return [str(summary_file), str(detailed_file), str(report_file)]
