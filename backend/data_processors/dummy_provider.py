import json
import os
from typing import Dict, Any, List


class DummyProvider:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        # Alternative location to support reading fi-mcp-dev test data directly if needed
        self.alt_base_dir = os.path.normpath(os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', '..', 'fi-mcp-dev', 'test_data_dir'))

    def _read(self, phone: str, name: str, default_json: str) -> Any:
        # Try primary base_dir
        path = os.path.join(self.base_dir, phone, f"{name}.json")
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        # Try alternative base_dir (fi-mcp-dev/test_data_dir)
        alt_path = os.path.join(self.alt_base_dir, phone, f"{name}.json")
        if os.path.exists(alt_path):
            with open(alt_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return json.loads(default_json)

    async def get_user_financial_data(self, phone: str) -> Dict[str, Any]:
        return {
            'netWorthResponse': self._read(phone, 'fetch_net_worth', '{}'),
            'bankTransactions': self._read(phone, 'fetch_bank_transactions', '[]'),
            'creditReport': self._read(phone, 'fetch_credit_report', '{}'),
            'epfDetails': self._read(phone, 'fetch_epf_details', '{}'),
            'mfTransactions': self._read(phone, 'fetch_mf_transactions', '[]'),
            'stockTransactions': self._read(phone, 'fetch_stock_transactions', '[]'),
            'userId': phone,
        }

