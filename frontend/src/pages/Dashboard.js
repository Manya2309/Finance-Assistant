import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
  Alert,
  Button,
  Tooltip,
} from '@mui/material';
import {
  AccountBalance,
  TrendingUp,
  TrendingDown,
  AttachMoney,
  CreditCard,
  Chat,
  Analytics,
  Assessment,
} from '@mui/icons-material';
import { PieChart, Pie, Cell, ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend } from 'recharts';
import { useNavigate } from 'react-router-dom';

const Dashboard = ({ user, sessionId, onSessionId }) => {
  const [financialData, setFinancialData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [loginUrl, setLoginUrl] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchFinancialData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.phoneNumber, sessionId]);

  const fetchFinancialData = async () => {
    try {
      setLoading(true);
      setError(null);
      setLoginUrl('');
      const params = new URLSearchParams();
      if (user?.phoneNumber) params.set('user_id', user.phoneNumber);
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 12000);
      const res = await fetch(`/api/financial-data?${params.toString()}` , { signal: controller.signal });
      clearTimeout(timeoutId);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const blob = data.data || {};
      const summary = blob.summary || {};
      const charts = blob.charts || {};
      const netWorth = Number(summary.net_worth || 0);
      const totalAssets = Number(summary.total_assets || 0);
      const totalLiabilities = Number(summary.total_liabilities || 0);
      const investments = (charts.investment_allocation || []).length ? charts.investment_allocation : [{ name: 'Assets', value: totalAssets, color: '#82ca9d' }];
      const monthlyTrend = charts.monthly_trend || [];
      const monthlyIncome = Number(summary.avg_monthly_income ?? (monthlyTrend.reduce((a, m) => a + (m.income || 0), 0) / Math.max(1, monthlyTrend.length)));
      const monthlyExpenses = Number(summary.avg_monthly_expenses ?? (monthlyTrend.reduce((a, m) => a + (m.expenses || 0), 0) / Math.max(1, monthlyTrend.length)));
      const normalized = {
        netWorth,
        assets: totalAssets,
        liabilities: totalLiabilities,
        monthlyIncome,
        monthlyExpenses,
        savings: Number(summary.monthly_savings ?? (monthlyIncome - monthlyExpenses)),
        investments,
        monthlyTrend,
      };
      setFinancialData(normalized);
    } catch (err) {
      if (err?.name === 'AbortError') {
        setError('Request timed out. Please try again.');
      } else {
        setError('Failed to fetch financial data');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleQuickAction = (action) => {
    switch (action) {
      case 'chat':
        navigate('/chat');
        break;
      case 'portfolio':
        navigate('/portfolio');
        break;
      case 'insights':
        navigate('/insights');
        break;
      case 'export':
        // Handle export functionality
        alert('Export functionality will be implemented soon!');
        break;
      default:
        break;
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ mb: 2 }}>
        {error}
      </Alert>
    );
  }

  if (loginUrl) {
    return (
      <Box>
        <Typography variant="h5" gutterBottom>
          Connect your Fi Money account
        </Typography>
        <Alert severity="info" sx={{ mb: 2 }}>
          To fetch your data, please log in using the link below. Keep this page open and return after logging in.
        </Alert>
        <Button variant="contained" color="primary" href={loginUrl} target="_blank" rel="noreferrer">
          Open Login Page
        </Button>
        <Button sx={{ ml: 2 }} variant="text" onClick={fetchFinancialData}>
          I have logged in. Refresh data
        </Button>
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Financial Dashboard
      </Typography>
      
      {user && (
        <Typography variant="subtitle1" color="text.secondary" sx={{ mb: 3 }}>
          Welcome back! Viewing data for user: {user.phoneNumber}
        </Typography>
      )}
      
      <Grid container spacing={3}>
        {/* Net Worth Card */}
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Net Worth
                  </Typography>
                  <Tooltip title={`Net Worth = Total Assets - Total Liabilities\n= ₹${financialData.assets.toLocaleString()} - ₹${financialData.liabilities.toLocaleString()}`} arrow>
                    <Typography variant="h4">
                      ₹{financialData.netWorth.toLocaleString()}
                    </Typography>
                  </Tooltip>
                </Box>
                <AccountBalance color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Assets Card */}
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Assets
                  </Typography>
                  <Tooltip title={`Total Assets = Sum of all asset values from net worth data`} arrow>
                    <Typography variant="h4">
                      ₹{financialData.assets.toLocaleString()}
                    </Typography>
                  </Tooltip>
                </Box>
                <TrendingUp color="success" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Liabilities Card */}
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Liabilities
                  </Typography>
                  <Tooltip title={`Total Liabilities = Sum of all liability values from net worth data`} arrow>
                    <Typography variant="h4">
                      ₹{financialData.liabilities.toLocaleString()}
                    </Typography>
                  </Tooltip>
                </Box>
                <TrendingDown color="error" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Monthly Savings Card */}
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Monthly Savings
                  </Typography>
                  <Tooltip title={`Monthly Savings = Avg Monthly Income - Avg Monthly Expenses\n= ₹${Math.round(financialData.monthlyIncome).toLocaleString()} - ₹${Math.round(financialData.monthlyExpenses).toLocaleString()}`} arrow>
                    <Typography variant="h4">
                      ₹{financialData.savings.toLocaleString()}
                    </Typography>
                  </Tooltip>
                </Box>
                <AttachMoney color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Investment Allocation Chart */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Investment Allocation
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={financialData.investments}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {financialData.investments.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <RechartsTooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Monthly Trend Chart */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Monthly Income vs Expenses
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={financialData.monthlyTrend}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <RechartsTooltip />
                  <Legend />
                  <Line type="monotone" dataKey="income" stroke="#8884d8" name="Income" />
                  <Line type="monotone" dataKey="expenses" stroke="#82ca9d" name="Expenses" />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Quick Actions */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Quick Actions
              </Typography>
              <Box display="flex" gap={2} flexWrap="wrap">
                <Button 
                  variant="contained" 
                  color="primary"
                  startIcon={<Chat />}
                  onClick={() => handleQuickAction('chat')}
                >
                  Chat with AI Assistant
                </Button>
                <Button 
                  variant="outlined" 
                  color="primary"
                  startIcon={<Analytics />}
                  onClick={() => handleQuickAction('portfolio')}
                >
                  View Portfolio Analysis
                </Button>
                <Button 
                  variant="outlined" 
                  color="primary"
                  startIcon={<Assessment />}
                  onClick={() => handleQuickAction('insights')}
                >
                  Get Financial Insights
                </Button>
                <Button 
                  variant="outlined" 
                  color="primary"
                  startIcon={<AttachMoney />}
                  onClick={() => handleQuickAction('export')}
                >
                  Export Data
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
