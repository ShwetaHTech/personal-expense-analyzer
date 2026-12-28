# Personal Expense Analyzer

A Python and SQLite-based application that imports, validates, categorizes, and analyzes personal financial transactions from Custom CSV, Google Pay, and PhonePe exports.

The application supports multiple users, prevents duplicate imports, stores transactions in SQLite, and generates monthly expense reports.

## Technologies Used

- Python 3
- SQLite
- SQL
- CSV
- Python Logging
- SHA-256 Hashing

## Key Features

- Import CSV files directly using their file paths.
- Support for Custom, Google Pay, and PhonePe CSV formats.
- Automatic CSV format detection.
- CSV validation and error handling.
- Person-wise transaction management.
- Duplicate file and transaction detection.
- SQLite database storage.
- Monthly expense and income reports.
- Source-wise and category-wise analysis.
- Application logging.

## Project Setup

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd personal-expense-analyzer
```

Ensure Python 3 is installed.

No external packages are required if the project uses only Python standard-library modules.

## How to Run

Use the following command format:

```bash
python main.py "CSV_FILE_PATH" --person "PERSON_NAME"
```

Examples:

```bash
python main.py "data/gpay.csv" --person "Pramod"

python main.py "data/phonepe.csv" --person "Pramod"

python main.py "path/to/custom.csv" --person "Shweta"
```

Optional month filter:

```bash
python main.py "data/phonepe.csv" --person "Pramod" --month 2026-12
```

The `--person` argument is mandatory.

## Supported CSV Formats

### Custom CSV

Required headers:

`transaction_date, description, amount, transaction_type`

### PhonePe CSV

Required headers:

`Date, Time, Transaction Details, Type, Amount (INR), Transaction ID, UTR No, Account`

### Google Pay CSV

Supports the supplied Google Pay statement export layout, including transaction details and UPI reference numbers.

Unsupported CSV formats are rejected before database insertion.

## Database

The application uses SQLite to store:

- Transaction details
- Person information
- Payment source
- External transaction IDs
- UTR numbers
- Account information
- File processing history

Existing database records are retained during the non-destructive schema migration. Back up your database before upgrading.

## Duplicate Detection

- Detects previously imported files using SHA-256 hashing.
- Checks file duplicates by person and payment source.
- Checks transaction IDs for duplicates.
- Checks UTR numbers across payment sources for the same person.

## Reports

Monthly reports are generated in the `output/` directory.

Reports include:

- Detailed transactions
- Total income
- Total expenses
- Net balance
- Category-wise expenses
- Source-wise transaction summaries

## Error Handling and Logging

The application handles:

- Missing files
- Empty CSV files
- Invalid dates and amounts
- Unsupported CSV formats
- Missing required columns
- Invalid transaction types

Application logs are stored in `logs/application.log`.

## Testing

Test the application with:

1. Valid Custom CSV files.
2. Google Pay CSV exports.
3. PhonePe CSV exports.
4. Invalid CSV files.
5. Repeated imports of the same file.
6. Different users and payment sources.

Verify generated reports and database records after importing transactions.

## Author

Personal Expense Analyzer – MCA Student Project