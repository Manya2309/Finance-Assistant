# AI-Powered Personal Finance Assistant

An end-to-end app that analyzes personal finance data with AI/ML. The backend (FastAPI + Python) computes analytics; the frontend (React + MUI + Recharts) renders dashboards, portfolio, insights, and a Gemini-powered chatbot.

## Features
- Financial dashboards with net worth, assets/liabilities, and allocation charts
- Monthly cashflow (income, expenses, net) with trends
- Category breakdown and top merchants by spend
- Anomaly detection on transactions
- Risk score, stability score (expense volatility), savings rate, debt ratio
- Insights page with rich charts and AI recommendations
- Chat assistant with structured answers (Title, Key figures, Insights, Recommendations, Next steps)

## How to Run
Backend (Windows PowerShell):
```
cd fi-finance-assistant/backend
python -m venv venv
./venv/Scripts/pip install -r requirements.txt
./venv/Scripts/python.exe main.py
```
Frontend:
```
cd fi-finance-assistant/frontend
npm install
npm start
```
Open http://localhost:3000 and sign in with a phone number that has data in `backend/test_data_dir/<phone>/` (for example: `2222222222`).

## Data Files (JSON)
Place files under `backend/test_data_dir/<phone>/`:
- `fetch_net_worth.json`: `netWorthResponse.assetValues/liabilityValues/totalNetWorthValue`
- `fetch_bank_transactions.json`: `bankTransactions: [{ bank, txns: [[amount, narration, date(YYYY-MM-DD), type(1=CREDIT,2=DEBIT,...), mode, currentBalance], ...]}]`
- `fetch_credit_report.json`: `{ credit_utilization, late_payments, recent_inquiries, ... }`

## AI/ML Analytics
- Cashflow trends from transaction types (credit=income, debit=expense)
- Savings rate = (avg_income − avg_expenses) / avg_income
- Expense volatility and Stability score = 100 − (volatility/avg_expenses)×100
- Category breakdown via keyword matching (e.g., SWIGGY→Food, CRED→Credit Card)
- Gini coefficient to measure spend concentration
- Anomaly detection (z-score outliers)
- Asset clustering (k-means) by value
- Gemini chatbot generates structured, skimmable answers using processed analytics

## Extending
- Add more months of transactions to improve trends and future forecasts
- Optionally add `category_mappings.json` and `holdings.json` for richer insights
