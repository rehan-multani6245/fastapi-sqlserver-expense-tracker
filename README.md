# Expense Tracker & Budget Analytics REST API

A backend REST API built with **FastAPI**, **SQLAlchemy ORM**, and **Microsoft SQL Server** to manage daily expenses, filter spending by category, and generate real-time monthly budget alerts.

## Tech Stack
- **Backend Framework:** FastAPI (Python)
- **Database:** Microsoft SQL Server (SSMS)
- **ORM & Driver:** SQLAlchemy, pyodbc
- **Data Validation:** Pydantic

## Key API Endpoints
- `POST /add-expense` — Add a new expense record with input validation
- `GET /expenses` — Retrieve all stored expenses
- `GET /expenses/{category_name}` — Filter expenses by category
- `GET /summary?budget=5000` — Category-wise spending breakdown (`SQL GROUP BY`) and monthly budget alert status
- `PUT /update-expense/{expense_id}` — Update an existing expense
- `DELETE /delete-expense/{expense_id}` — Delete an expense record

## How to Run Locally
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Update the SQL Server connection string in `main.py` with your local server name.
3. Start the server:
   ```bash
   fastapi dev main.py
   ```
4. Open Swagger UI at `http://127.0.0` to test the APIs.
