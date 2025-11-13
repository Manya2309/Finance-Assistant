import asyncio
import json
import logging
import httpx
from urllib.parse import urlparse, parse_qs
from typing import Dict, Any, List, Optional
from mcp.client.streamable_http import streamablehttp_client
from mcp.client.session import ClientSession

logger = logging.getLogger(__name__)

class FiMCPClient:
    def __init__(self, server_url: str = "http://localhost:8080/mcp/stream"):
        """Initialize Fi MCP client"""
        self.server_url = server_url
        # Persist server-assigned session ID across requests (captured from login URL or transport)
        self.session_id = None

    def _headers(self) -> Dict[str, str]:
        # Use server-assigned session if available; include both casings to be safe
        return ({"mcp-session-id": self.session_id, "Mcp-Session-Id": self.session_id} if self.session_id else {})

    def _maybe_update_session_from_login(self, data: Any) -> None:
        try:
            if isinstance(data, dict) and data.get("status") == "login_required":
                login_url = data.get("login_url") or data.get("loginUrl")
                if login_url:
                    parsed = urlparse(login_url)
                    qs = parse_qs(parsed.query)
                    session_ids = qs.get("sessionId")
                    if session_ids:
                        self.session_id = session_ids[0]
                        logger.info(f"Captured MCP session from login URL: {self.session_id}")
        except Exception as parse_err:
            logger.warning(f"Failed to extract session from login URL: {parse_err}")

    def set_session_id(self, session_id: Optional[str]) -> None:
        """Explicitly set the MCP session ID to reuse an existing login session."""
        self.session_id = session_id
    
    async def get_user_financial_data(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive financial data for a user.
        NOTE: For development/demo, bypass auth by injecting phone_number directly; server will serve test data.
        """
        try:
            # Use a single persistent stream/session for all tool calls so the server sees one session
            async with streamablehttp_client(self.server_url, headers=self._headers()) as (read_stream, write_stream, get_session_id):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    # Capture server-assigned session ID
                    if not self.session_id:
                        self.session_id = get_session_id()
                        if self.session_id:
                            logger.info(f"Established MCP session: {self.session_id}")

                    def _parse(result, default_json: str):
                        if result and hasattr(result, 'content'):
                            content = result.content[0].text if result.content else default_json
                            data = json.loads(content)
                            self._maybe_update_session_from_login(data)
                            return data
                        return json.loads(default_json)

                    params = {"phone_number": user_id}
                    net_worth = _parse(await session.call_tool("fetch_net_worth", params), "{}")
                    bank_transactions = _parse(await session.call_tool("fetch_bank_transactions", params), "[]")
                    credit_report = _parse(await session.call_tool("fetch_credit_report", params), "{}")
                    epf_details = _parse(await session.call_tool("fetch_epf_details", params), "{}")
                    mf_transactions = _parse(await session.call_tool("fetch_mf_transactions", params), "[]")
                    stock_transactions = _parse(await session.call_tool("fetch_stock_transactions", params), "[]")

                    return {
                        'netWorthResponse': net_worth,
                        'bankTransactions': bank_transactions,
                        'creditReport': credit_report,
                        'epfDetails': epf_details,
                        'mfTransactions': mf_transactions,
                        'stockTransactions': stock_transactions,
                        'userId': user_id,
                        'timestamp': asyncio.get_event_loop().time()
                    }

        except Exception as e:
            logger.error(f"Error getting financial data for user {user_id}: {str(e)}")
            return {'error': f'Failed to get financial data: {str(e)}'}
    
    async def get_net_worth(self, user_id: str) -> Dict[str, Any]:
        """Get net worth data"""
        try:
            async with streamablehttp_client(self.server_url, headers=self._headers()) as (read_stream, write_stream, get_session_id):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    if not self.session_id:
                        self.session_id = get_session_id()
                        if self.session_id:
                            logger.info(f"Established MCP session: {self.session_id}")
                    # Call the fetch_net_worth tool
                    result = await session.call_tool("fetch_net_worth", {"phone_number": user_id})
                    # Parse the result
                    if result and hasattr(result, 'content'):
                        content = result.content[0].text if result.content else "{}"
                        data = json.loads(content)
                        self._maybe_update_session_from_login(data)
                        return data
                    return {}
        except Exception as e:
            logger.error(f"Error fetching net worth: {str(e)}")
            return {}
    
    async def get_bank_transactions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get bank transactions"""
        try:
            async with streamablehttp_client(self.server_url, headers=self._headers()) as (read_stream, write_stream, get_session_id):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    if not self.session_id:
                        self.session_id = get_session_id()
                        if self.session_id:
                            logger.info(f"Established MCP session: {self.session_id}")
                    # Call the fetch_bank_transactions tool
                    result = await session.call_tool("fetch_bank_transactions", {"phone_number": user_id})
                    # Parse the result
                    if result and hasattr(result, 'content'):
                        content = result.content[0].text if result.content else "[]"
                        data = json.loads(content)
                        self._maybe_update_session_from_login(data)
                        return data
                    return []
        except Exception as e:
            logger.error(f"Error fetching bank transactions: {str(e)}")
            return []
    
    async def get_credit_report(self, user_id: str) -> Dict[str, Any]:
        """Get credit report"""
        try:
            async with streamablehttp_client(self.server_url, headers=self._headers()) as (read_stream, write_stream, get_session_id):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    if not self.session_id:
                        self.session_id = get_session_id()
                        if self.session_id:
                            logger.info(f"Established MCP session: {self.session_id}")
                    # Call the fetch_credit_report tool
                    result = await session.call_tool("fetch_credit_report", {"phone_number": user_id})
                    # Parse the result
                    if result and hasattr(result, 'content'):
                        content = result.content[0].text if result.content else "{}"
                        data = json.loads(content)
                        self._maybe_update_session_from_login(data)
                        return data
                    return {}
        except Exception as e:
            logger.error(f"Error fetching credit report: {str(e)}")
            return {}
    
    async def get_epf_details(self, user_id: str) -> Dict[str, Any]:
        """Get EPF details"""
        try:
            async with streamablehttp_client(self.server_url, headers=self._headers()) as (read_stream, write_stream, get_session_id):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    if not self.session_id:
                        self.session_id = get_session_id()
                        if self.session_id:
                            logger.info(f"Established MCP session: {self.session_id}")
                    # Call the fetch_epf_details tool
                    result = await session.call_tool("fetch_epf_details", {"phone_number": user_id})
                    # Parse the result
                    if result and hasattr(result, 'content'):
                        content = result.content[0].text if result.content else "{}"
                        data = json.loads(content)
                        self._maybe_update_session_from_login(data)
                        return data
                    return {}
        except Exception as e:
            logger.error(f"Error fetching EPF details: {str(e)}")
            return {}
    
    async def get_mf_transactions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get mutual fund transactions"""
        try:
            async with streamablehttp_client(self.server_url, headers=self._headers()) as (read_stream, write_stream, _):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    # Call the fetch_mf_transactions tool
                    result = await session.call_tool("fetch_mf_transactions", {"phone_number": user_id})
                    # Parse the result
                    if result and hasattr(result, 'content'):
                        content = result.content[0].text if result.content else "[]"
                        data = json.loads(content)
                        self._maybe_update_session_from_login(data)
                        return data
                    return []
        except Exception as e:
            logger.error(f"Error fetching MF transactions: {str(e)}")
            return []
    
    async def get_stock_transactions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get stock transactions"""
        try:
            async with streamablehttp_client(self.server_url, headers=self._headers()) as (read_stream, write_stream, _):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    # Call the fetch_stock_transactions tool
                    result = await session.call_tool("fetch_stock_transactions", {"phone_number": user_id})
                    # Parse the result
                    if result and hasattr(result, 'content'):
                        content = result.content[0].text if result.content else "[]"
                        data = json.loads(content)
                        self._maybe_update_session_from_login(data)
                        return data
                    return []
        except Exception as e:
            logger.error(f"Error fetching stock transactions: {str(e)}")
            return []
    
    async def get_portfolio_data(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive portfolio data"""
        try:
            net_worth = await self.get_net_worth(user_id)
            mf_transactions = await self.get_mf_transactions(user_id)
            stock_transactions = await self.get_stock_transactions(user_id)
            
            return {
                'netWorth': net_worth,
                'mutualFunds': mf_transactions,
                'stocks': stock_transactions,
                'totalValue': self._calculate_total_portfolio_value(net_worth, mf_transactions, stock_transactions)
            }
            
        except Exception as e:
            logger.error(f"Error getting portfolio data: {str(e)}")
            return {}
    
    def _calculate_total_portfolio_value(self, net_worth: Dict, mf_data: List, stock_data: List) -> float:
        """Calculate total portfolio value"""
        try:
            total = 0.0
            
            # Add net worth assets
            if net_worth and 'netWorthResponse' in net_worth:
                assets = net_worth['netWorthResponse'].get('assetValues', [])
                for asset in assets:
                    value = asset.get('value', {})
                    if 'units' in value:
                        total += float(value['units'])
            
            # Add mutual fund values
            for mf in mf_data:
                if isinstance(mf, dict) and 'value' in mf:
                    total += float(mf['value'])
            
            # Add stock values
            for stock in stock_data:
                if isinstance(stock, dict) and 'value' in stock:
                    total += float(stock['value'])
            
            return total
            
        except Exception as e:
            logger.error(f"Error calculating portfolio value: {str(e)}")
            return 0.0
