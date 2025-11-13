import logging
from typing import Dict, Any, List, Optional
from .gemini_client import GeminiClient
import math

logger = logging.getLogger(__name__)

class FinancialAnalyzer:
    def __init__(self, gemini_client: GeminiClient):
        """Initialize financial analyzer with Gemini client"""
        self.gemini_client = gemini_client
    
    async def generate_financial_insight(
        self, 
        user_message: str, 
        financial_data: Dict[str, Any]
    ) -> str:
        """Generate comprehensive financial insights"""
        try:
            # Data from the backend is already normalized (contains keys like
            # 'net_worth', 'assets', 'liabilities', 'transactions', 'investments', 'epf', and 'summary').
            # Use it directly so Gemini sees the full, correct dataset.
            processed_data = financial_data
            
            # Generate AI response
            response = await self.gemini_client.generate_financial_insight(
                user_message=user_message,
                financial_data=processed_data
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error in financial analyzer: {str(e)}")
            # Deterministic, data-driven fallback (no external calls)
            try:
                summary = processed_data.get('summary', {}) if 'processed_data' in locals() else {}
                total_assets = float(summary.get('total_assets', 0))
                total_liabilities = float(summary.get('total_liabilities', 0))
                net_worth = float(summary.get('net_worth', total_assets - total_liabilities))
                debt_ratio = float(summary.get('debt_to_asset_ratio', 0))
                asset_count = int(summary.get('asset_count', 0))
                liability_count = int(summary.get('liability_count', 0))
                txn_count = int(summary.get('transaction_count', 0))
                parts = [
                    f"Here's a quick summary based on your current data:",
                    f"- Net worth: ₹{int(net_worth):,}",
                    f"- Assets: ₹{int(total_assets):,} across {asset_count} entries",
                    f"- Liabilities: ₹{int(total_liabilities):,} across {liability_count} entries",
                    f"- Transactions available: {txn_count}",
                ]
                # Simple recommendation based on debt ratio
                if total_assets > 0:
                    if debt_ratio > 0.5:
                        parts.append("- Consider reducing high-interest debt to improve your debt-to-asset ratio.")
                    elif debt_ratio > 0.2:
                        parts.append("- Your debt level is moderate. Prioritize paying down costlier loans.")
                    else:
                        parts.append("- Healthy debt levels. Continue regular investing and maintain an emergency fund.")
                return "\n".join(parts)
            except Exception:
                return "I'm sorry, I encountered an error while analyzing your financial data."
    
    async def analyze_portfolio(self, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze investment portfolio"""
        try:
            # Extract key portfolio metrics
            total_value = portfolio_data.get('total_value', 0)
            assets = portfolio_data.get('assets', [])
            
            # Calculate basic metrics
            analysis = {
                'total_value': total_value,
                'asset_count': len(assets),
                'diversification_score': self._calculate_diversification(assets),
                'risk_score': self._calculate_risk_score(assets),
                'recommendations': self._generate_portfolio_recommendations(assets)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing portfolio: {str(e)}")
            return {'error': 'Failed to analyze portfolio'}

    async def ml_analytics(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Run ML analytics: anomalies, clustering, credit risk, cashflow trends, category breakdown.
        Expects processed payload from DataProcessor (with summary and charts).
        """
        try:
            anomalies = []
            transactions = data.get('transactions', [])  # processed keeps original structure here
            # Flatten possible bank -> txns structure
            flat_txns = []
            for bank in transactions if isinstance(transactions, list) else []:
                if isinstance(bank, dict):
                    for row in bank.get('txns', []):
                        if isinstance(row, (list, tuple)) and len(row) >= 4:
                            flat_txns.append({
                                'amount': float(row[0]),
                                'narration': str(row[1]),
                                'date': str(row[2]),
                                'type': int(row[3]) if str(row[3]).isdigit() else None,
                            })
                        elif isinstance(row, dict):
                            flat_txns.append({
                                'amount': float(row.get('amount', 0)),
                                'narration': str(row.get('narration', '')),
                                'date': str(row.get('date')), 
                                'type': int(row.get('transactionType')) if str(row.get('transactionType', '')).isdigit() else None,
                            })
            amounts = [t.get('amount', 0) for t in flat_txns if isinstance(t, dict) and 'amount' in t]
            if len(amounts) >= 5:
                import numpy as np
                arr = np.array(amounts, dtype=float)
                mean = arr.mean()
                std = arr.std() if arr.std() > 0 else 1.0
                zscores = (arr - mean) / std
                for idx, z in enumerate(zscores.tolist()):
                    if abs(z) > 2.5:
                        anomalies.append({'index': idx, 'amount': amounts[idx], 'zscore': z})

            clusters = []
            assets = data.get('assets', [])
            if len(assets) >= 3:
                from sklearn.cluster import KMeans
                import numpy as np
                vals = np.array([[float((a.get('value') or {}).get('units', 0))] for a in assets])
                k = min(3, len(assets))
                km = KMeans(n_clusters=k, n_init=10, random_state=42)
                labels = km.fit_predict(vals).tolist()
                for i, a in enumerate(assets):
                    clusters.append({
                        'name': a.get('netWorthAttribute'),
                        'value': float((a.get('value') or {}).get('units', 0)),
                        'cluster': int(labels[i])
                    })

            cr = data.get('credit_score') or {}
            utilization = float((cr.get('credit_utilization') or 0))
            late = int((cr.get('late_payments') or 0))
            inquiries = int((cr.get('recent_inquiries') or 0))
            base = 700
            score = max(300, min(900, base - utilization * 2 - late * 10 - inquiries * 5))

            # Cashflow trend from processed charts
            monthly_trend = (data.get('charts') or {}).get('monthly_trend', [])
            monthly_cashflow = [
                {
                    'month': row.get('month'),
                    'income': float(row.get('income', 0)),
                    'expenses': float(row.get('expenses', 0)),
                    'net': float(row.get('income', 0)) - float(row.get('expenses', 0))
                }
                for row in monthly_trend
            ]
            # Simple spending forecast (next 3 periods using last observed month values)
            spending_forecast = []
            if monthly_cashflow:
                last = monthly_cashflow[-1]
                for i in range(1, 4):
                    spending_forecast.append({'period': f'+{i}', 'projected_spend': float(last.get('expenses', 0))})

            # Basic transaction categorization using keywords on narration
            category_totals: Dict[str, float] = {}
            def add_cat(cat: str, amt: float):
                category_totals[cat] = category_totals.get(cat, 0.0) + abs(float(amt))
            for tx in flat_txns:
                narr = (tx.get('narration') or '').upper()
                amt = float(tx.get('amount', 0))
                ttype = tx.get('type')
                if ttype == 2 or amt < 0:  # expenses
                    if 'SWIGGY' in narr or 'ZOMATO' in narr:
                        add_cat('Food', amt)
                    elif 'UBER' in narr or 'OLA' in narr:
                        add_cat('Transport', amt)
                    elif 'CRED' in narr or 'CREDIT CARD' in narr:
                        add_cat('Credit Card', amt)
                    elif 'ACT BROADBAND' in narr or 'BILL' in narr or 'ELECTRIC' in narr or 'BILLDESK' in narr:
                        add_cat('Utilities', amt)
                    elif 'AMAZON' in narr or 'FLIPKART' in narr:
                        add_cat('Shopping', amt)
                    else:
                        add_cat('Other', amt)
            category_breakdown = [
                {'category': k, 'value': v} for k, v in sorted(category_totals.items(), key=lambda x: -x[1])
            ]

            # Savings rate from processed summary
            summary = data.get('summary') or {}
            avg_income = float(summary.get('avg_monthly_income', 0))
            avg_expenses = float(summary.get('avg_monthly_expenses', 0))
            savings_rate = (avg_income - avg_expenses) / avg_income * 100 if avg_income > 0 else 0.0

            # Volatility (std dev) of monthly expenses and stability score
            try:
                expense_series = [float(row.get('expenses', 0)) for row in monthly_cashflow] if monthly_cashflow else []
                if len(expense_series) >= 2:
                    mean_exp = sum(expense_series) / len(expense_series)
                    var_exp = sum((x - mean_exp) ** 2 for x in expense_series) / (len(expense_series) - 1)
                    volatility = math.sqrt(var_exp)
                else:
                    volatility = 0.0
            except Exception:
                volatility = 0.0
            # Stability score 0-100 (lower volatility => higher stability). Heuristic scaling
            stability_score = max(0, min(100, 100 - (volatility / (avg_expenses + 1e-6)) * 100)) if avg_expenses > 0 else 50

            # Gini coefficient on category breakdown
            def gini(values: List[float]) -> float:
                try:
                    n = len(values)
                    if n == 0:
                        return 0.0
                    sorted_vals = sorted(values)
                    cum = 0.0
                    for i, v in enumerate(sorted_vals, start=1):
                        cum += i * v
                    total = sum(sorted_vals)
                    if total == 0:
                        return 0.0
                    return (2 * cum) / (n * total) - (n + 1) / n
                except Exception:
                    return 0.0
            gini_spend = gini([row['value'] for row in category_breakdown]) if category_breakdown else 0.0

            # Top merchants/keywords by absolute spend from narration
            merchant_totals: Dict[str, float] = {}
            def add_merchant(name: str, amt: float):
                if not name:
                    return
                merchant_totals[name] = merchant_totals.get(name, 0.0) + abs(float(amt))
            for tx in flat_txns:
                narr = (tx.get('narration') or '').upper()
                amt = float(tx.get('amount', 0))
                ttype = tx.get('type')
                if ttype == 2 or amt < 0:
                    # crude extraction: take first token before '-' or space as merchant keyword
                    key = narr.split('-')[0].split(' ')[0][:30]
                    add_merchant(key, amt)
            top_merchants = [
                {'merchant': k, 'value': v} for k, v in sorted(merchant_totals.items(), key=lambda x: -x[1])[:8]
            ]

            return {
                'anomalies': anomalies,
                'clusters': clusters,
                'credit_risk_score': score,
                'summary': summary,
                'monthly_cashflow': monthly_cashflow,
                'spending_forecast': spending_forecast,
                'category_breakdown': category_breakdown,
                'savings_rate': savings_rate
                , 'volatility': float(volatility)
                , 'stability_score': float(stability_score)
                , 'gini_spend': float(gini_spend)
                , 'top_merchants': top_merchants
            }
        except Exception as e:
            logger.error(f"Error in ml analytics: {str(e)}")
            return {'error': 'Failed to compute ML analytics'}
    
    async def detect_anomalies(self, transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect financial anomalies"""
        try:
            anomalies = []
            
            # Simple anomaly detection logic
            amounts = [t.get('amount', 0) for t in transactions]
            if amounts:
                mean_amount = sum(amounts) / len(amounts)
                threshold = mean_amount * 3  # 3x mean for anomaly
                
                for transaction in transactions:
                    if abs(transaction.get('amount', 0)) > threshold:
                        anomalies.append({
                            'transaction': transaction,
                            'reason': 'Unusually large amount',
                            'severity': 'high' if abs(transaction.get('amount', 0)) > threshold * 2 else 'medium'
                        })
            
            return {
                'anomalies_found': anomalies,
                'total_transactions': len(transactions),
                'risk_level': 'high' if len(anomalies) > 5 else 'medium' if len(anomalies) > 0 else 'low'
            }
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            return {'error': 'Failed to detect anomalies'}
    
    def _process_financial_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process and structure financial data for analysis"""
        try:
            processed = {
                'net_worth': data.get('netWorthResponse', {}),
                'assets': data.get('assetValues', []),
                'liabilities': data.get('liabilityValues', []),
                'transactions': data.get('transactions', []),
                'investments': data.get('mutualFunds', []),
                'credit_score': data.get('creditScore', {}),
                'epf': data.get('epfDetails', {})
            }
            
            # Calculate summary metrics
            total_assets = sum([a.get('value', {}).get('units', 0) for a in processed['assets']])
            total_liabilities = sum([l.get('value', {}).get('units', 0) for l in processed['liabilities']])
            
            processed['summary'] = {
                'total_assets': total_assets,
                'total_liabilities': total_liabilities,
                'net_worth': total_assets - total_liabilities,
                'debt_to_asset_ratio': total_liabilities / total_assets if total_assets > 0 else 0
            }
            
            return processed
            
        except Exception as e:
            logger.error(f"Error processing financial data: {str(e)}")
            return data
    
    def _calculate_diversification(self, assets: List[Dict[str, Any]]) -> int:
        """Calculate portfolio diversification score (0-100)"""
        try:
            if not assets:
                return 0
            
            # Count different asset types
            asset_types = set()
            for asset in assets:
                asset_type = asset.get('netWorthAttribute', '')
                asset_types.add(asset_type)
            
            # Simple diversification score based on number of asset types
            base_score = min(len(asset_types) * 20, 100)
            
            return base_score
            
        except Exception as e:
            logger.error(f"Error calculating diversification: {str(e)}")
            return 50
    
    def _calculate_risk_score(self, assets: List[Dict[str, Any]]) -> int:
        """Calculate portfolio risk score (0-100)"""
        try:
            if not assets:
                return 50
            
            # Simple risk calculation based on asset types
            risk_score = 50  # Base score
            
            for asset in assets:
                asset_type = asset.get('netWorthAttribute', '')
                
                # Adjust risk based on asset type
                if 'EQUITY' in asset_type or 'STOCK' in asset_type:
                    risk_score += 10
                elif 'DEBT' in asset_type or 'FIXED_DEPOSIT' in asset_type:
                    risk_score -= 5
                elif 'GOLD' in asset_type:
                    risk_score += 5
            
            return max(0, min(100, risk_score))
            
        except Exception as e:
            logger.error(f"Error calculating risk score: {str(e)}")
            return 50
    
    def _generate_portfolio_recommendations(self, assets: List[Dict[str, Any]]) -> List[str]:
        """Generate portfolio recommendations"""
        recommendations = []
        
        try:
            # Analyze current portfolio
            equity_count = sum(1 for a in assets if 'EQUITY' in a.get('netWorthAttribute', ''))
            debt_count = sum(1 for a in assets if 'DEBT' in a.get('netWorthAttribute', ''))
            
            if equity_count == 0:
                recommendations.append("Consider adding equity investments for growth potential")
            
            if debt_count == 0:
                recommendations.append("Consider adding debt instruments for stability")
            
            if len(assets) < 3:
                recommendations.append("Diversify your portfolio with more asset classes")
            
            if not recommendations:
                recommendations.append("Your portfolio looks well-balanced. Continue regular investments.")
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            recommendations.append("Unable to generate specific recommendations at this time")
        
        return recommendations
