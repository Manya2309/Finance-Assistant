import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Box } from '@mui/material';

// Components
import Header from './components/Header';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Chat from './pages/Chat';
import Portfolio from './pages/Portfolio';
import Insights from './pages/Insights';
import Settings from './pages/Settings';

// Create theme
const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    fontFamily: 'Roboto, Arial, sans-serif',
  },
});

function App() {
  const [user, setUser] = useState(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [sessionIdsByUser, setSessionIdsByUser] = useState(() => {
    try {
      const raw = localStorage.getItem('mcpSessionIdsByUser');
      return raw ? JSON.parse(raw) : {};
    } catch {
      return {};
    }
  });

  const handleLogin = (phoneNumber) => {
    setUser({ phoneNumber });
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    setUser(null);
    setIsAuthenticated(false);
    // Keep session map; users may relogin later
  };

  // Protected Route component
  const ProtectedRoute = ({ children }) => {
    if (!isAuthenticated) {
      return <Navigate to="/login" replace />;
    }
    return children;
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        {isAuthenticated ? (
          <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
            <Header user={user} onLogout={handleLogout} />
            <Box component="main" sx={{ flexGrow: 1, p: 3 }}>
              <Routes>
                <Route path="/" element={
                  <ProtectedRoute>
                    <Dashboard 
                      user={user} 
                      sessionId={user ? (sessionIdsByUser[user.phoneNumber] || '') : ''}
                      onSessionId={(sid) => {
                        if (!user) return;
                        setSessionIdsByUser(prev => {
                          const next = { ...prev, [user.phoneNumber]: sid || '' };
                          try { localStorage.setItem('mcpSessionIdsByUser', JSON.stringify(next)); } catch {}
                          return next;
                        });
                      }}
                    />
                  </ProtectedRoute>
                } />
                <Route path="/chat" element={
                  <ProtectedRoute>
                    <Chat 
                      user={user} 
                      sessionId={user ? (sessionIdsByUser[user.phoneNumber] || '') : ''}
                      onSessionId={(sid) => {
                        if (!user) return;
                        setSessionIdsByUser(prev => {
                          const next = { ...prev, [user.phoneNumber]: sid || '' };
                          try { localStorage.setItem('mcpSessionIdsByUser', JSON.stringify(next)); } catch {}
                          return next;
                        });
                      }}
                    />
                  </ProtectedRoute>
                } />
                <Route path="/portfolio" element={
                  <ProtectedRoute>
                    <Portfolio 
                      user={user} 
                      sessionId={user ? (sessionIdsByUser[user.phoneNumber] || '') : ''}
                      onSessionId={(sid) => {
                        if (!user) return;
                        setSessionIdsByUser(prev => {
                          const next = { ...prev, [user.phoneNumber]: sid || '' };
                          try { localStorage.setItem('mcpSessionIdsByUser', JSON.stringify(next)); } catch {}
                          return next;
                        });
                      }}
                    />
                  </ProtectedRoute>
                } />
                <Route path="/insights" element={
                  <ProtectedRoute>
                    <Insights user={user} sessionId={user ? (sessionIdsByUser[user.phoneNumber] || '') : ''} />
                  </ProtectedRoute>
                } />
                <Route path="/settings" element={
                  <ProtectedRoute>
                    <Settings user={user} />
                  </ProtectedRoute>
                } />
                <Route path="/login" element={<Navigate to="/" replace />} />
              </Routes>
            </Box>
          </Box>
        ) : (
          <Routes>
            <Route path="/login" element={<Login onLogin={handleLogin} />} />
            <Route path="*" element={<Navigate to="/login" replace />} />
          </Routes>
        )}
      </Router>
    </ThemeProvider>
  );
}

export default App;
