
"""Summary calculations for Personal Expense Analyzer API."""

from database import get_connection


def get_expense_summary(person_name=None, month=None):
    conditions = []
    parameters = []

    if person_name:
        conditions.append("t.person_name = ?")
        parameters.append(person_name)

    if month:
        conditions.append("substr(t.transaction_date, 1, 7) = ?")
        parameters.append(month)

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    with get_connection() as connection:

        totals = connection.execute(
            f"""
            SELECT
                COALESCE(SUM(
                    CASE WHEN t.transaction_type = 'Credit'
                    THEN t.amount ELSE 0 END
                ), 0) AS total_income,

                COALESCE(SUM(
                    CASE WHEN t.transaction_type = 'Debit'
                    THEN t.amount ELSE 0 END
                ), 0) AS total_expenses,

                COUNT(*) AS total_transactions

            FROM transactions t
            {where_clause}
            """,
            parameters
        ).fetchone()

        category_rows = connection.execute(
            f"""
            SELECT
                c.category_name,
                COALESCE(SUM(t.amount), 0) AS total_amount

            FROM transactions t

            JOIN categories c
                ON t.category_id = c.id

            {where_clause}
            {"AND" if where_clause else "WHERE"}
                t.transaction_type = 'Debit'

            GROUP BY c.category_name
            ORDER BY total_amount DESC
            """,
            parameters
        ).fetchall()

        monthly_rows = connection.execute(
            f"""
            SELECT
                substr(t.transaction_date, 1, 7) AS month,

                COALESCE(SUM(
                    CASE WHEN t.transaction_type = 'Credit'
                    THEN t.amount ELSE 0 END
                ), 0) AS income,

                COALESCE(SUM(
                    CASE WHEN t.transaction_type = 'Debit'
                    THEN t.amount ELSE 0 END
                ), 0) AS expenses

            FROM transactions t

            {where_clause}

            GROUP BY substr(t.transaction_date, 1, 7)
            ORDER BY month
            """,
            parameters
        ).fetchall()

    total_income = float(totals["total_income"])
    total_expenses = float(totals["total_expenses"])

    return {
        "person_name": person_name,
        "month_filter": month,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": round(total_income - total_expenses, 2),
        "total_transactions": totals["total_transactions"],

        "category_breakdown": [
            {
                "category": row["category_name"],
                "amount": float(row["total_amount"])
            }
            for row in category_rows
        ],

        "monthly_summary": [
            {
                "month": row["month"],
                "income": float(row["income"]),
                "expenses": float(row["expenses"]),
                "balance": round(
                    float(row["income"]) - float(row["expenses"]), 2
                )
            }
            for row in monthly_rows
        ]
    }
