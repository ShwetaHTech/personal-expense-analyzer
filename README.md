# Personal Expense Analyzer

A Python-based personal finance management application that imports, validates, categorizes, stores, and analyzes financial transactions from multiple payment sources.

The application supports both a command-line interface (CLI) and a REST API built using FastAPI. It uses SQLite for persistent storage and provides transaction summaries, history tracking, duplicate detection, and financial reports.

## Key Features

- Import transactions from Custom CSV, Google Pay, and PhonePe.
- Automatically detect CSV formats.
- Validate transaction records and handle invalid data.
- Manage transactions for multiple users.
- Detect duplicate files using SHA-256 hashing.
- Prevent duplicate transaction imports.
- Store transactions in an SQLite database.
- Generate monthly income and expense summaries.
- View transaction history and individual import details.
- Generate financial reports with category-wise breakdowns.
- Access application functionality through REST APIs.
- Automated API testing using pytest.

## Technologies Used

- Python 3.10
- FastAPI
- SQLite
- SQL
- Uvicorn
- Pytest
- HTTPX
- CSV Processing
- Python Logging
- SHA-256 Hashing

## Project Structure

```text
personal-expense-analyzer/
│
├── app/
│   ├── main.py
│   ├── routers/
│   │   └── expenses.py
│   └── services/
│       ├── expense_api_service.py
│       ├── summary_service.py
│       ├── history_service.py
│       └── report_service.py
│
├── csv_handlers/
├── validators/
├── database/
├── data/
├── logs/
├── output/
├── tests/
│   ├── conftest.py
│   └── test_api.py
│
├── main.py
├── database.py
├── categories.py
├── expense_service.py
├── logger_config.py
├── report_generator.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd personal-expense-analyzer
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Command-Line Application

Run the application using:

```bash
python main.py "CSV_FILE_PATH" --person "PERSON_NAME"
```

Examples:

```bash
python main.py "data/gpay.csv" --person "Pramod"

python main.py "data/phonepe.csv" --person "Pramod"

python main.py "path/to/custom.csv" --person "Shweta"
```

Filter transactions by month:

```bash
python main.py "data/phonepe.csv" --person "Pramod" --month 2026-12
```

The `--person` argument is mandatory.

## Supported CSV Formats

### Custom CSV

Required headers:

```text
transaction_date,description,amount,transaction_type
```

### PhonePe CSV

Supports the PhonePe export format with fields such as:

- Date
- Time
- Transaction Details
- Type
- Amount (INR)
- Transaction ID
- UTR No
- Account

### Google Pay CSV

Supports the supplied Google Pay statement export format, including transaction details and UPI reference information.

## FastAPI Application

Start the API server:

```bash
python -m uvicorn app.main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000
```

Interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

## REST API Endpoints

Base path: `/api/v1/expenses`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload` | Upload and process a CSV file |
| GET | `/summary` | Get income and expense summary |
| GET | `/history` | View file processing history |
| GET | `/history/{history_id}` | View individual history details |
| GET | `/reports` | Generate financial reports |

Additional application endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application status |
| GET | `/health` | Health check |

Use Swagger UI to explore request parameters, upload files, and test API responses.

## Database

The application uses SQLite for persistent storage.

Database information includes:

- Transaction details
- Person information
- Payment source
- External transaction IDs
- UTR numbers
- Account information
- File processing history

Existing database records are preserved during the supported schema migration.

## Duplicate Detection

The application provides:

- SHA-256-based file duplicate detection.
- Person-wise and source-wise file duplicate checks.
- Transaction ID duplicate checks.
- UTR-based duplicate checks.

## Reports

Financial reports include:

- Total income
- Total expenses
- Net balance
- Category-wise expense breakdown
- Transaction details
- Monthly summaries

Generated reports are stored in the `output/` directory.

## Automated Testing

The project uses pytest and FastAPI TestClient.

Run all tests:

```bash
pytest -v
```

Test coverage includes:

- Home and health endpoints
- Successful CSV uploads
- Duplicate uploads
- Invalid file extensions
- Summary API
- History API
- Individual history details
- Reports API
- Invalid dates and date ranges
- Pagination validation

Current test result: **14 passed**.

## Error Handling and Logging

The application handles missing files, invalid dates, incorrect amounts, unsupported CSV formats, missing required columns, and invalid transaction types.

Application logs are stored in:

```text
logs/application.log
```

## Author

**Shweta Hanamant Kumbhar**

MCA Student | Personal Expense Analyzer Project