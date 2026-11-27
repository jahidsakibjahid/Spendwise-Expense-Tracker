# Personal Expense Tracker API

A backend REST API built with FastAPI, SQLite, SQLAlchemy and JWT authentication.

## Features
- User registration and login (hashed passwords + JWT)
- Income and expense CRUD
- Per-user income/expense categories
- Monthly income, expense and balance summary
- Transaction filtering by type, category, date range and title search
- Interactive Swagger API documentation

## Requirements
- Python 3.10+
- VS Code (recommended)

## Run on Windows PowerShell

```powershell
cd Personal-Expense-Tracker
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

If PowerShell blocks activation, run this once in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open:
- API: http://127.0.0.1:8000
- Swagger docs: http://127.0.0.1:8000/docs

SQLite database file `expense_tracker.db` is created automatically.

## Quick test in Swagger
1. `POST /auth/register` with name, email, password (minimum 8 characters).
2. Click **Authorize**. Use the `/auth/login` endpoint to obtain a token. In Swagger's Authorize dialog, enter username=email and password; then authorize.
3. `GET /categories/` to see default categories.
4. Create a transaction with `POST /transactions/`.
5. Try `GET /transactions/` with filters.
6. Try `GET /summary/monthly`.

For `/auth/login`, Swagger uses OAuth2 password form fields: `username` is your email and `password` is your password.

## Important
- Every user's records are isolated by their account.
- Use a strong `SECRET_KEY` and environment variables before deploying publicly.
- This starter project uses SQLite for simple local setup. Do not expose the development server directly to the public internet.
- https://spendwise-6i4m.onrender.com
