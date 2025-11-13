import logging
import json
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DataProcessor:
    def __init__(self):
        """Initialize data processor"""
        pass
    
    def process_financial_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process and structure financial data for analysis"""
        try:
            logger.info(f"Processing financial data keys: {list(data.keys())}")
            
            net_worth_blob = data.get('netWorthResponse', {})
            logger.info(f"Net worth blob type: {type(net_worth_blob)}, keys: {list(net_worth_blob.keys()) if isinstance(net_worth_blob, dict) else 'Not a dict'}")
            
            # Handle nested structure - the actual net worth data might be nested
            actual_net_worth = net_worth_blob
            if isinstance(net_worth_blob, dict) and 'netWorthResponse' in net_worth_blob:
                actual_net_worth = net_worth_blob['netWorthResponse']
                logger.info(f"Found nested netWorthResponse, using that instead. Keys: {list(actual_net_worth.keys()) if isinstance(actual_net_worth, dict) else 'Not a dict'}")
            
            assets_list = actual_net_worth.get('assetValues', []) if isinstance(actual_net_worth, dict) else []
            liabilities_list = actual_net_worth.get('liabilityValues', []) if isinstance(actual_net_worth, dict) else []
            transactions = data.get('bankTransactions', [])
            mf = data.get('mfTransactions', [])
            stocks = data.get('stockTransactions', [])

            processed = {
                'net_worth': actual_net_worth or {},
                'assets': assets_list,
                'liabilities': liabilities_list,
                'transactions': transactions,
                'investments': mf,
                'credit_score': data.get('creditReport', {}),
                'epf': data.get('epfDetails', {}),
                'stocks': stocks
            }
            
            logger.info(f"Processed data summary: assets={len(processed['assets'])}, liabilities={len(processed['liabilities'])}, transactions={len(processed['transactions'])}")
            
            # Calculate summary metrics
            def _get_units(entry: Dict[str, Any]) -> float:
                try:
                    value = entry.get('value', {})
                    units = value.get('units', 0)
                    return float(units)
                except Exception:
                    return 0.0

            total_assets = sum([_get_units(a) for a in processed['assets']])
            total_liabilities = sum([_get_units(l) for l in processed['liabilities']])
            
            processed['summary'] = {
                'total_assets': total_assets,
                'total_liabilities': total_liabilities,
                'net_worth': total_assets - total_liabilities,
                'debt_to_asset_ratio': total_liabilities / total_assets if total_assets > 0 else 0,
                'asset_count': len(processed['assets']),
                'liability_count': len(processed['liabilities']),
                'transaction_count': len(processed['transactions']),
                'investment_count': len(processed['investments'])
            }
            
            # Build chart-friendly structures
            monthly_trend = self._build_monthly_trend(processed['transactions'])
            processed['charts'] = {
                'investment_allocation': [
                    {
                        'name': a.get('netWorthAttribute', 'Unknown'),
                        'value': float((a.get('value') or {}).get('units', 0)),
                        'color': '#8884d8'
                    }
                    for a in processed['assets']
                    if float((a.get('value') or {}).get('units', 0)) > 0
                ],
                'monthly_trend': monthly_trend
            }

            # Income/expense metrics and savings
            avg_income = sum([m.get('income', 0) for m in monthly_trend]) / max(1, len(monthly_trend)) if monthly_trend else 0.0
            avg_expenses = sum([m.get('expenses', 0) for m in monthly_trend]) / max(1, len(monthly_trend)) if monthly_trend else 0.0
            last_income = monthly_trend[-1].get('income', 0) if monthly_trend else 0.0
            last_expenses = monthly_trend[-1].get('expenses', 0) if monthly_trend else 0.0
            processed['summary']['avg_monthly_income'] = float(avg_income)
            processed['summary']['avg_monthly_expenses'] = float(avg_expenses)
            processed['summary']['monthly_savings'] = float(last_income - last_expenses if last_income or last_expenses else avg_income - avg_expenses)

            # Portfolio performance (very simple placeholder using MF/stocks if available)
            processed['portfolio'] = {
                'total_value': total_assets,
                'total_return': 0,
                'return_percentage': 0,
                'risk_score': 50,
                'diversification_score': min(100, max(0, len(processed['assets']) * 10)),
                'allocation': [
                    {
                        'name': a.get('netWorthAttribute', 'Unknown'),
                        'value': float((a.get('value') or {}).get('units', 0)) / total_assets * 100 if total_assets > 0 else 0,
                        'color': '#8884d8'
                    }
                    for a in processed['assets']
                ],
                'performance': self._build_performance_series(processed['assets'])
            }

            return processed
            
        except Exception as e:
            logger.error(f"Error processing financial data: {str(e)}")
            return data
    
    def process_net_worth(self, net_worth_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process net worth data for analysis"""
        try:
            if not net_worth_data:
                return {}
            
            processed = {
                'total_net_worth': net_worth_data.get('totalNetWorthValue', {}),
                'assets': net_worth_data.get('assetValues', []),
                'liabilities': net_worth_data.get('liabilityValues', []),
                'breakdown': self._calculate_asset_breakdown(net_worth_data.get('assetValues', []))
            }
            
            return processed
            
        except Exception as e:
            logger.error(f"Error processing net worth: {str(e)}")
            return {}
    
    def analyze_spending_patterns(self, transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze spending patterns from transactions"""
        try:
            if not transactions:
                return {'error': 'No transactions available'}
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame(transactions)
            
            # Basic spending analysis
            analysis = {
                'total_transactions': len(transactions),
                'total_spent': df[df['amount'] < 0]['amount'].sum() if 'amount' in df.columns else 0,
                'total_received': df[df['amount'] > 0]['amount'].sum() if 'amount' in df.columns else 0,
                'average_transaction': df['amount'].mean() if 'amount' in df.columns else 0,
                'largest_transaction': df['amount'].max() if 'amount' in df.columns else 0,
                'monthly_trend': self._calculate_monthly_trend(df)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing spending patterns: {str(e)}")
            return {'error': 'Failed to analyze spending patterns'}
    
    def analyze_investment_performance(self, investments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze investment performance"""
        try:
            if not investments:
                return {'error': 'No investments available'}
            
            analysis = {
                'total_investments': len(investments),
                'total_value': sum([inv.get('value', 0) for inv in investments]),
                'performance_metrics': self._calculate_performance_metrics(investments),
                'asset_allocation': self._calculate_asset_allocation(investments)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing investment performance: {str(e)}")
            return {'error': 'Failed to analyze investment performance'}
    
    def export_data(self, data: Dict[str, Any], format: str = "json", date_range: Optional[Dict[str, str]] = None) -> str:
        """Export data in various formats"""
        try:
            if format.lower() == "json":
                return json.dumps(data, indent=2, default=str)
            elif format.lower() == "csv":
                return self._convert_to_csv(data)
            elif format.lower() == "pdf":
                return self._convert_to_pdf(data)
            else:
                return json.dumps(data, indent=2, default=str)
                
        except Exception as e:
            logger.error(f"Error exporting data: {str(e)}")
            return json.dumps({'error': 'Failed to export data'})
    
    def _calculate_asset_breakdown(self, assets: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate asset breakdown by type"""
        try:
            breakdown = {}
            total_value = 0
            
            for asset in assets:
                asset_type = asset.get('netWorthAttribute', 'Unknown')
                value = asset.get('value', {}).get('units', 0)
                
                if asset_type not in breakdown:
                    breakdown[asset_type] = 0
                
                breakdown[asset_type] += value
                total_value += value
            
            # Convert to percentages
            if total_value > 0:
                breakdown = {k: (v / total_value) * 100 for k, v in breakdown.items()}
            
            return breakdown
            
        except Exception as e:
            logger.error(f"Error calculating asset breakdown: {str(e)}")
            return {}
    
    def _calculate_monthly_trend(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate monthly spending trend"""
        try:
            if 'date' not in df.columns or 'amount' not in df.columns:
                return {}
            
            # Convert date column to datetime
            df['date'] = pd.to_datetime(df['date'])
            df['month'] = df['date'].dt.to_period('M')
            
            # Group by month and sum amounts
            monthly_trend = df.groupby('month')['amount'].sum().to_dict()
            
            return {str(k): float(v) for k, v in monthly_trend.items()}
            
        except Exception as e:
            logger.error(f"Error calculating monthly trend: {str(e)}")
            return {}

    def _build_monthly_trend(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Return income vs expense monthly series using transactionType (1=CREDIT, 2=DEBIT)."""
        try:
            if not transactions:
                return []
            # Normalize container: can be a list of banks or an object with key 'bankTransactions'
            container = transactions
            if isinstance(container, dict) and 'bankTransactions' in container:
                container = container.get('bankTransactions')
            # Flatten bank -> txns
            rows = []
            for bank in container if isinstance(container, list) else []:
                if isinstance(bank, dict):
                    for row in bank.get('txns', []):
                        if isinstance(row, dict):
                            amt = float(row.get('amount', 0))
                            dt = row.get('date')
                            ttype = int(row.get('transactionType', 0)) if 'transactionType' in row else None
                            rows.append({'amount': amt, 'date': dt, 'type': ttype})
                        elif isinstance(row, (list, tuple)) and len(row) >= 4:
                            # Schema: [amount, narration, date, type, mode, balance]
                            amt = float(row[0])
                            dt = row[2]
                            try:
                                ttype = int(row[3])
                            except Exception:
                                ttype = None
                            rows.append({'amount': amt, 'date': dt, 'type': ttype})
            if not rows:
                return []
            df = pd.DataFrame(rows)
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df = df.dropna(subset=['date'])
            df['month'] = df['date'].dt.to_period('M').astype(str)
            # Income: type==1, Expense: type==2. Fallback: positive=income, negative=expense
            df['is_income'] = df['type'].apply(lambda x: True if x == 1 else (False if x == 2 else None))
            income_df = df[(df['is_income'] == True) | ((df['is_income'].isna()) & (df['amount'] > 0))]
            expense_df = df[(df['is_income'] == False) | ((df['is_income'].isna()) & (df['amount'] < 0))]
            income = income_df.groupby('month')['amount'].sum()
            expense = expense_df.groupby('month')['amount'].sum().abs()
            months = sorted(set(income.index).union(set(expense.index)))
            series = []
            for m in months:
                series.append({
                    'month': m,
                    'income': float(income.get(m, 0)),
                    'expenses': float(expense.get(m, 0))
                })
            return series
        except Exception:
            return []

    def _build_performance_series(self, assets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create a synthetic performance series from asset values for charts."""
        try:
            vals = [float((a.get('value') or {}).get('units', 0)) for a in assets]
            if not vals:
                return []
            # Build a simple 6-period series with small random-like variation (deterministic)
            base = sum(vals) / max(1, len(vals))
            series = []
            for i in range(6):
                pct = ((i - 3) * 2)  # -6, -4, -2, 0, 2, 4 (percent points)
                series.append({'month': f'M{i+1}', 'return': pct})
            return series
        except Exception:
            return []
    
    def _calculate_performance_metrics(self, investments: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate investment performance metrics"""
        try:
            if not investments:
                return {}
            
            total_invested = sum([inv.get('invested_amount', 0) for inv in investments])
            current_value = sum([inv.get('current_value', 0) for inv in investments])
            
            if total_invested > 0:
                return {
                    'total_return': current_value - total_invested,
                    'return_percentage': ((current_value - total_invested) / total_invested) * 100,
                    'total_invested': total_invested,
                    'current_value': current_value
                }
            else:
                return {
                    'total_return': 0,
                    'return_percentage': 0,
                    'total_invested': 0,
                    'current_value': current_value
                }
                
        except Exception as e:
            logger.error(f"Error calculating performance metrics: {str(e)}")
            return {}
    
    def _calculate_asset_allocation(self, investments: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate asset allocation percentages"""
        try:
            if not investments:
                return {}
            
            total_value = sum([inv.get('current_value', 0) for inv in investments])
            
            if total_value <= 0:
                return {}
            
            allocation = {}
            for inv in investments:
                asset_type = inv.get('asset_type', 'Unknown')
                value = inv.get('current_value', 0)
                
                if asset_type not in allocation:
                    allocation[asset_type] = 0
                
                allocation[asset_type] += value
            
            # Convert to percentages
            allocation = {k: (v / total_value) * 100 for k, v in allocation.items()}
            
            return allocation
            
        except Exception as e:
            logger.error(f"Error calculating asset allocation: {str(e)}")
            return {}
    
    def _convert_to_csv(self, data: Dict[str, Any]) -> str:
        """Convert data to CSV format"""
        try:
            # This is a simplified CSV conversion
            # In a real implementation, you'd handle nested structures properly
            csv_lines = []
            
            if isinstance(data, dict):
                for key, value in data.items():
                    if isinstance(value, (str, int, float)):
                        csv_lines.append(f"{key},{value}")
                    else:
                        csv_lines.append(f"{key},{json.dumps(value)}")
            
            return "\n".join(csv_lines)
            
        except Exception as e:
            logger.error(f"Error converting to CSV: {str(e)}")
            return "error,conversion_failed"
    
    def _convert_to_pdf(self, data: Dict[str, Any]) -> str:
        """Convert data to PDF format (placeholder)"""
        try:
            # This would integrate with a PDF library like reportlab
            # For now, return a placeholder
            return "PDF data would be generated here"
            
        except Exception as e:
            logger.error(f"Error converting to PDF: {str(e)}")
            return "PDF generation failed"
