
"""History retrieval service for Personal Expense Analyzer API."""

from database import get_connection


def get_processing_history(person_name=None, status=None, limit=20, offset=0):
    conditions = []
    parameters = []

    if person_name:
        conditions.append("person_name = ?")
        parameters.append(person_name)

    if status:
        conditions.append("status = ?")
        parameters.append(status)

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    with get_connection() as connection:
        total = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM file_processing_history
            {where_clause}
            """,
            parameters
        ).fetchone()["total"]

        rows = connection.execute(
            f"""
            SELECT
                id,
                file_name,
                person_name,
                source,
                total_records,
                success_records,
                failed_records,
                status,
                started_at,
                completed_at,
                error_message
            FROM file_processing_history
            {where_clause}
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            parameters + [limit, offset]
        ).fetchall()

    return {
        "total_records": total,
        "limit": limit,
        "offset": offset,
        "history": [dict(row) for row in rows]
    }


def get_history_details(history_id):
    """Retrieve details of one file processing history record."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                id,
                file_name,
                person_name,
                source,
                total_records,
                success_records,
                failed_records,
                status,
                started_at,
                completed_at,
                error_message
            FROM file_processing_history
            WHERE id = ?
            """,
            (history_id,)
        ).fetchone()

    if row is None:
        return None

    return dict(row)
