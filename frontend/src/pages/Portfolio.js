import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  LinearProgress,
  Chip,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Tooltip,
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  PieChart as PieChartIcon,
} from '@mui/icons-material';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend } from 'recharts';

const Portfolio = ({ user, sessionId, onSessionId }) => {
  const [portfolioData, setPortfolioData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [loginUrl, setLoginUrl] = useState('');

  useEffect(() => {
    const fetchPortfolio = async () => {
      try {
        setLoading(true);
        setError(null);
        setLoginUrl('');
        const params = new URLSearchParams();
        if (user?.phoneNumber) params.set('user_id', user.phoneNumber);
        if (sessionId) params.set('session_id', sessionId);
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 12000);
        const res = await fetch(`/api/financial-data?${params.toString()}`, { signal: controller.signal });
        clearTimeout(timeoutId);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const payload = await res.json();
        if (payload.session_id && typeof onSessionId === 'function') onSessionId(payload.session_id);
        if (payload.status === 'login_required') {
          setLoginUrl(payload.login_url || '');
          setPortfolioData(null);
          return;
        }
        const blob = payload.data || {};
        const portfolio = blob.portfolio || { total_value: 0, total_return: 0, return_percentage: 0, risk_score: 50, diversification_score: 0, allocation: [], performance: [] };
        const assets = (blob.assets || []).map(a => ({
          name: a.netWorthAttribute,
          type: 'Asset',
          value: Number(a?.value?.units || 0),
          return: 0,
          allocation: 0,
        }));
        const allocation = portfolio.allocation && portfolio.allocation.length ? portfolio.allocation : (assets.length ? assets.map(a => ({ name: a.name, value: portfolio.total_value ? (a.value * 100) / portfolio.total_value : 0, color: '#8884d8' })) : []);
        // Populate per-asset allocation for the holdings table
        const totalVal = Number(portfolio.total_value || 0) || assets.reduce((acc, a) => acc + (isNaN(a.value) ? 0 : a.value), 0);
        const assetsWithAllocation = assets.map(a => ({
          ...a,
          allocation: totalVal ? Number(((a.value / totalVal) * 100).toFixed(2)) : 0,
        }));
        const performance = portfolio.performance || [];
        setPortfolioData({
          totalValue: Number(portfolio.total_value || 0),
          totalReturn: Number(portfolio.total_return || 0),
          returnPercentage: Number(portfolio.return_percentage || 0),
          riskScore: Number(portfolio.risk_score || 50),
          diversificationScore: Number(portfolio.diversification_score || 0),
          assets: assetsWithAllocation,
          allocation,
          performance,
        });
      } catch (e) {
        if (e?.name === 'AbortError') {
          setError('Request timed out. Please try again.');
        } else {
          setError('Failed to fetch portfolio data');
        }
        setPortfolioData(null);
      } finally {
        setLoading(false);
      }
    };
    fetchPortfolio();
  }, [user, sessionId]);

  if (loading) {
    return <Typography>Loading...</Typography>;
  }

  if (error) {
    return <Typography color="error">{error}</Typography>;
  }

  if (loginUrl) {
    return (
      <Box>
        <Typography variant="h5" gutterBottom>
          Connect your Fi Money account
        </Typography>
        <Button variant="contained" color="primary" href={loginUrl} target="_blank" rel="noreferrer">
          Open Login Page
        </Button>
        <Button sx={{ ml: 2 }} variant="text" onClick={() => {
          // retrigger effect by updating state dependency
          setLoading(true);
          setTimeout(() => setLoading(false), 1);
        }}>
          I have logged in. Refresh data
        </Button>
      </Box>
    );
  }

  if (!portfolioData) {
    return <Typography>Loading...</Typography>;
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom sx={{ fontWeight: 700 }}>
        Portfolio Overview
      </Typography>

      {user && (
        <Typography variant="subtitle1" color="text.secondary" sx={{ mb: 3 }}>
          Portfolio data for user: {user.phoneNumber}
        </Typography>
      )}

      <Grid container spacing={3}>
        {/* Portfolio Summary Cards */}
        <Grid item xs={12} md={3}>
          <Card sx={{ borderRadius: 3, boxShadow: 3 }}>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Portfolio Value
              </Typography>
              <Tooltip title={`Sum of all asset values from net worth data`} arrow>
                <Typography variant="h4">
                  ₹{portfolioData.totalValue.toLocaleString()}
                </Typography>
              </Tooltip>
              {/* Removed real-time returns display */}
            </CardContent>
          </Card>
        </Grid>

        {/* Total Return card removed (real-time returns not available) */}

        <Grid item xs={12} md={3}>
          <Card sx={{ borderRadius: 3, boxShadow: 3 }}>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Risk Score
              </Typography>
              <Tooltip title={`Heuristic score based on asset mix; higher equity share ⇒ higher risk.`} arrow>
                <Typography variant="h4">
                  {portfolioData.riskScore}/100
                </Typography>
              </Tooltip>
              <LinearProgress 
                variant="determinate" 
                value={portfolioData.riskScore} 
                sx={{ mt: 1 }}
                color={portfolioData.riskScore > 70 ? 'error' : 'primary'}
              />
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card sx={{ borderRadius: 3, boxShadow: 3 }}>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Diversification
              </Typography>
              <Tooltip title={`Based on number of distinct asset types in your holdings.`} arrow>
                <Typography variant="h4">
                  {portfolioData.diversificationScore}/100
                </Typography>
              </Tooltip>
              <LinearProgress 
                variant="determinate" 
                value={portfolioData.diversificationScore} 
                sx={{ mt: 1 }}
                color="success"
              />
            </CardContent>
          </Card>
        </Grid>

        {/* Asset Allocation Chart */}
        <Grid item xs={12} md={6}>
          <Card sx={{ borderRadius: 3, boxShadow: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Asset Allocation
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={portfolioData.allocation}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {portfolioData.allocation.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <RechartsTooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Performance chart removed (returns not available) */}

        {/* Holdings Table */}
        <Grid item xs={12}>
          <Card sx={{ borderRadius: 3, boxShadow: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Holdings
              </Typography>
              <TableContainer component={Paper}>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>Asset Name</TableCell>
                      <TableCell>Type</TableCell>
                      <TableCell align="right">Value (₹)</TableCell>
                      <TableCell align="right">Allocation (%)</TableCell>
                      {/* Return column removed */}
                      <TableCell align="center">Actions</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {portfolioData.assets.map((asset, index) => (
                      <TableRow key={index}>
                        <TableCell>{asset.name}</TableCell>
                        <TableCell>
                          <Chip 
                            label={asset.type} 
                            size="small" 
                            color="primary" 
                            variant="outlined" 
                          />
                        </TableCell>
                        <TableCell align="right">
                          {asset.value.toLocaleString()}
                        </TableCell>
                        <TableCell align="right">
                          {asset.allocation}%
                        </TableCell>
                        {/* Return cell removed */}
                        <TableCell align="center">
                          <Button size="small" variant="outlined">
                            Details
                          </Button>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* AI Insights Placeholder (uses static recommendations for now) */}
        <Grid item xs={12}>
          <Card sx={{ borderRadius: 3, boxShadow: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>AI Insights</Typography>
              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <Typography variant="subtitle1" color="primary" gutterBottom>Portfolio Strengths</Typography>
                  <ul>
                    <li>Good diversification across asset classes</li>
                    <li>Strong performance in equity investments</li>
                    <li>Balanced risk-return profile</li>
                    <li>Regular SIP contributions</li>
                  </ul>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Typography variant="subtitle1" color="error" gutterBottom>Areas for Improvement</Typography>
                  <ul>
                    <li>Consider increasing international exposure</li>
                    <li>Add more debt instruments for stability</li>
                    <li>Review high-expense ratio funds</li>
                    <li>Rebalance portfolio quarterly</li>
                  </ul>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Portfolio;
