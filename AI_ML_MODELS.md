# AI/ML Models and Metrics

This document explains every prediction and conclusion: what it is, how it’s computed, why it matters, and where in code it lives.

## Pipeline Overview

- Processing and normalization: `backend/data_processors/data_processor.py`
- Analytics and ML: `backend/ai_engine/financial_analyzer.py`
- APIs:
  - `GET /api/financial-data` → normalized payload with `summary`, `charts`, `portfolio`
  - `GET /api/analytics` → ML analytics (cashflow, categories, anomalies, risk, stability, merchants, etc.)

---

## Core Financial Metrics (Deterministic)

### Net Worth, Assets, Liabilities
- How: Sum of `netWorthResponse.assetValues[].value.units` and `liabilityValues[].value.units`.
- Where: `DataProcessor.process_financial_data`
- Why: Primary measure of overall financial position.

### Monthly Cashflow (Income, Expenses, Net)
- How: Parse bank transactions; type 1=CREDIT (income), 2=DEBIT (expense). Group by month and sum.
- Where: `DataProcessor._build_monthly_trend`
- Why: Foundation for savings evaluation, trend analysis, and budgeting.

### Savings Rate
- Formula: `(avg_monthly_income - avg_monthly_expenses) / avg_monthly_income`
- Where: `DataProcessor.process_financial_data` (summary) and surfaced in `ml_analytics`
- Why: Gauges surplus vs deficit on a typical month.

### Debt-to-Asset Ratio
- Formula: `total_liabilities / total_assets`
- Where: `DataProcessor.process_financial_data` (summary)
- Why: High ratios indicate leverage risk; low ratios indicate stronger balance sheets.

---

## Spend Analytics

### Category Breakdown
- How: Keyword-based classification from narration (e.g., SWIGGY/ZOMATO→Food, UBER/OLA→Transport, CRED/CREDIT CARD→Credit Card, BILL/BILLDESK/ACT BROADBAND→Utilities, AMAZON/FLIPKART→Shopping, else Other). Totals per category are computed.
- Where: `FinancialAnalyzer.ml_analytics`
- Why: Reveals where money is spent; enables budgeting and targeted reductions.
- Limitations: Keyword rules are heuristic; you can improve accuracy by adding a labeled mapping file.

### Top Merchants
- How: Extract simple merchant keyword from narration (first token) and rank by absolute spend.
- Where: `FinancialAnalyzer.ml_analytics`
- Why: Illuminates the biggest vendors in your outflows; useful for negotiations and habit tracking.

### Spend Concentration (Gini Coefficient)
- How: Compute Gini over category totals.
- Where: `FinancialAnalyzer.ml_analytics`
- Why: High Gini means spend is concentrated in few categories; low Gini indicates diversification.

---

## Anomaly and Risk Models

### Anomaly Detection (Z-score Outliers)
- How: Convert transaction amounts to a vector and compute z-scores. Flag outliers with |z| > 2.5.
- Where: `FinancialAnalyzer.ml_analytics`
- Why: Highlights unusual, potentially erroneous or fraudulent transactions.
- Parameters: Threshold 2.5 balances sensitivity and false positives for small samples.

### Credit Risk Score (Heuristic)
- Inputs: `credit_utilization`, `late_payments`, `recent_inquiries`
- How: Start from base 700, subtract `2×utilization + 10×late_payments + 5×inquiries`, clamp to [300, 900].
- Where: `FinancialAnalyzer.ml_analytics`
- Why: Lightweight proxy for credit risk when only limited fields are available.
- Interpretation: >700 Good, 600–700 Fair, <600 Needs attention (adjust cutoffs as needed).

### Expense Volatility and Stability Score
- Volatility: Standard deviation of monthly expenses.
- Stability Score: `100 − (volatility / avg_expenses) × 100`, clipped to [0, 100].
- Where: `FinancialAnalyzer.ml_analytics`
- Why: Smoother expenses imply predictability and better planning; low stability suggests variable lifestyle or irregular costs.

---

## Portfolio Evaluation (Structure-Driven)

### Asset Clustering (K-means)
- How: K-means (k≤3) on asset values to group into small/medium/large buckets.
- Where: `FinancialAnalyzer.ml_analytics`
- Why: Helps quickly summarize distribution of holdings.
- Notes: With few assets, clusters are approximations; not performance-related.

### Diversification Score
- How: Count distinct asset types and scale to [0, 100] (min(len(types)×20, 100)).
- Where: `DataProcessor.process_financial_data` → `portfolio.diversification_score`
- Why: Variety of asset classes often reduces portfolio risk.

---

## Recommendations & Budgeting

### AI Recommendations (Rules + Context)
- How: Derived from observed metrics (savings rate, debt ratio, risk score, categories) using rule-of-thumb heuristics and surfaced in the frontend.
- Where: `FinancialAnalyzer.ml_analytics` and `frontend/src/pages/Insights.js`
- Why: Converts raw metrics into actionable steps.

### Budget Suggestions (Frontend)
- How: For the top spend categories, propose a 10% reduction and quantify the monthly impact.
- Where: `frontend/src/pages/Insights.js` (`buildBudgetSuggestions`)
- Why: Offers immediate, practical levers to improve savings.

---

## Assumptions & Limitations
- Transaction schema uses type 1/2 for income/expense; if missing, amount sign is used.
- Category rules are heuristic; mislabeled narrations may occur.
- Risk score is a simplified proxy; not a bureau score.
- Asset clustering does not measure returns; it only groups by current values.

## How to Improve Further
- Provide 12–24 months of transactions to enable forecasting (ARIMA/LSTM) and seasonality.
- Add a `category_mappings.json` to improve classification.
- Enrich credit report with utilization trend and DP buckets; refine risk scoring.
- Add holdings-level details (MF/stock cost basis) to compute true returns and XIRR.

