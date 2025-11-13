from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class FinancialValue(BaseModel):
    currency_code: str
    units: str

class AssetValue(BaseModel):
    net_worth_attribute: str
    value: FinancialValue

class LiabilityValue(BaseModel):
    net_worth_attribute: str
    value: FinancialValue

class NetWorthResponse(BaseModel):
    asset_values: List[AssetValue]
    liability_values: List[LiabilityValue]
    total_net_worth_value: FinancialValue

class Transaction(BaseModel):
    id: str
    amount: float
    currency: str
    description: str
    date: datetime
    category: Optional[str] = None
    account_id: Optional[str] = None

class Investment(BaseModel):
    id: str
    name: str
    type: str
    current_value: float
    invested_amount: float
    return_percentage: float
    purchase_date: datetime

class CreditReport(BaseModel):
    credit_score: int
    credit_history_length: int
    total_accounts: int
    open_accounts: int
    closed_accounts: int
    payment_history: Dict[str, Any]

class EPFDetails(BaseModel):
    uan: str
    account_balance: FinancialValue
    employer_contribution: FinancialValue
    employee_contribution: FinancialValue
    interest_earned: FinancialValue

class FinancialData(BaseModel):
    user_id: str
    net_worth: NetWorthResponse
    transactions: List[Transaction]
    investments: List[Investment]
    credit_report: Optional[CreditReport] = None
    epf_details: Optional[EPFDetails] = None
    timestamp: datetime
