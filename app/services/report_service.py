
"""Report generation service for Personal Expense Analyzer API."""

from database import get_connection


def generate_expense_report(
    person_name=None,
    start_date=None,
    end_date=None,
    limit=100,
    offset=0
):
    conditions = []
    parameters = []

    if person_name:
        conditions.append("t.person_name = ?")
        parameters.append(person_name)

    if start_date:
        conditions.append("t.transaction_date >= ?")
        parameters.append(start_date)

    if end_date:
        conditions.append("t.transaction_date <= ?")
        parameters.append(end_date)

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

        categories = connection.execute(
            f"""
            SELECT
                c.category_name,
                SUM(t.amount) AS total_amount
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            {where_clause}
            {"AND" if where_clause else "WHERE"}
                t.transaction_type = 'Debit'
            GROUP BY c.category_name
            ORDER BY total_amount DESC
            """,
            parameters
        ).fetchall()

        transactions = connection.execute(
            f"""
            SELECT
                t.id,
                t.transaction_date,
                t.description,
                t.amount,
                t.transaction_type,
                c.category_name AS category,
                t.person_name,
                t.source
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            {where_clause}
            ORDER BY t.transaction_date DESC, t.id DESC
            LIMIT ? OFFSET ?
            """,
            parameters + [limit, offset]
        ).fetchall()

    total_income = float(totals["total_income"])
    total_expenses = float(totals["total_expenses"])

    return {
        "person_name": person_name,
        "start_date": start_date,
        "end_date": end_date,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": round(total_income - total_expenses, 2),
        "total_transactions": totals["total_transactions"],
        "category_breakdown": [
            {
                "category": row["category_name"],
                "amount": float(row["total_amount"])
            }
            for row in categories
        ],
        "transactions": [
            dict(row) for row in transactions
        ],
        "limit": limit,
        "offset": offset
    }
