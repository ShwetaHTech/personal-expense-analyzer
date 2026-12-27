
# Personal Expense Analyzer

A Python and SQLite-based Personal Expense Analyzer that imports CSV transactions, categorizes income and expenses, tracks file-processing history, prevents duplicate file imports, maintains application logs and generates monthly reports.

## Technologies Used

- Python 3
- SQLite
- SQL
- CSV
- Python Logging
- hashlib (SHA-256)

## Project Structure

personal-expense-analyzer/

- main.py
- database.py
- categories.py
- logger_config.py
- expense_service.py
- report_generator.py
- data/transactions.csv
- database/expenses.db
- logs/application.log
- output/expense_summary.csv
- output/detailed_transactions.csv
- output/monthly_report.txt

## Features

1. CSV transaction import.
2. Transaction validation.
3. Debit and Credit identification.
4. Automatic expense categorization.
5. SQLite database storage.
6. File processing history.
7. Duplicate file protection.
8. Monthly expense analysis.
9. CSV and TXT report generation.
10. Application logging.

## Installation

Install Python 3.

No external Python packages are required.

Check Python installation:

```bash
python --version
```

## Run the Application

Open the terminal in the project directory.

```bash
python main.py
```

To process another CSV file:

```bash
python main.py data/transactions.csv
```

To generate a report for a particular month:

```bash
python main.py data/transactions.csv --month 2026-12
```

## Input CSV Format

The CSV file must contain:

- transaction_date
- description
- amount
- transaction_type

Date format: YYYY-MM-DD

Transaction type: Debit or Credit.

## Generated Reports

The application generates:

1. expense_summary.csv
2. detailed_transactions.csv
3. monthly_report.txt

All reports are stored inside the output folder.

## Database

SQLite database file:

database/expenses.db

Tables:

- categories
- transactions
- file_processing_history

## Logging

Application logs are stored in:

logs/application.log

## Duplicate Protection

The application uses SHA-256 hashing to identify previously processed CSV files.

## Testing

Test the application using:

1. Valid transaction records.
2. Invalid transaction records.
3. Empty CSV file.
4. Duplicate CSV file.
5. Different monthly transaction records.

Verify that generated reports match the database records.

## Author

Personal Expense Analyzer - Student Project
