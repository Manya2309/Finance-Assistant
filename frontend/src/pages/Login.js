import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Alert,
  CircularProgress,
  Paper,
  Container,
} from '@mui/material';
import {
  Phone,
  Lock,
  AccountCircle,
  Visibility,
  VisibilityOff,
} from '@mui/icons-material';

const Login = ({ onLogin }) => {
  const [step, setStep] = useState('phone'); // 'phone' or 'otp'
  const [phoneNumber, setPhoneNumber] = useState('');
  const [otp, setOtp] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  // Available test phone numbers from fi-mcp-dev
  const validPhoneNumbers = [
    '1010101010', '1111111111', '1212121212', '1313131313', '1414141414',
    '2020202020', '2121212121', '2222222222', '2525252525', '3333333333',
    '4444444444', '5555555555', '6666666666', '7777777777', '8888888888', '9999999999'
  ];

  // Mock OTP for demo (in real app, this would come from backend)
  const mockOtp = '123456';

  const handlePhoneSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    // Validate phone number
    if (!validPhoneNumbers.includes(phoneNumber)) {
      setError('Invalid phone number. Please use one of the test numbers.');
      setLoading(false);
      return;
    }

    // Simulate OTP sending
    await new Promise(resolve => setTimeout(resolve, 1000));
    setStep('otp');
    setLoading(false);
  };

  const handleOtpSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    // Validate OTP
    if (otp !== mockOtp) {
      setError('Invalid OTP. Please enter 123456');
      setLoading(false);
      return;
    }

    // Simulate login process
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // Login successful
    onLogin(phoneNumber.trim());
    setLoading(false);
  };

  const handleBackToPhone = () => {
    setStep('phone');
    setOtp('');
    setError('');
  };

  return (
    <Container maxWidth="sm">
      <Box
        sx={{
          minHeight: '100vh',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        }}
      >
        <Card sx={{ width: '100%', maxWidth: 400, boxShadow: 3 }}>
          <CardContent sx={{ p: 4 }}>
            <Box sx={{ textAlign: 'center', mb: 3 }}>
              <AccountCircle sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
              <Typography variant="h4" gutterBottom>
                AI Finance Assistant
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {step === 'phone' ? 'Enter your phone number to continue' : 'Enter OTP to verify'}
              </Typography>
            </Box>

            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}

            {step === 'phone' ? (
              <Box component="form" onSubmit={handlePhoneSubmit}>
                <TextField
                  fullWidth
                  label="Phone Number"
                  value={phoneNumber}
                  onChange={(e) => setPhoneNumber(e.target.value)}
                  placeholder="Enter 10-digit phone number"
                  InputProps={{
                    startAdornment: <Phone sx={{ mr: 1, color: 'text.secondary' }} />,
                  }}
                  sx={{ mb: 3 }}
                  disabled={loading}
                />

                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  <strong>Test Phone Numbers:</strong>
                </Typography>
                <Box sx={{ mb: 3 }}>
                  <Typography variant="caption" color="text.secondary">
                    {validPhoneNumbers.slice(0, 8).join(', ')}
                  </Typography>
                  <br />
                  <Typography variant="caption" color="text.secondary">
                    {validPhoneNumbers.slice(8).join(', ')}
                  </Typography>
                </Box>

                <Button
                  type="submit"
                  fullWidth
                  variant="contained"
                  size="large"
                  disabled={!phoneNumber || loading}
                  sx={{ mb: 2 }}
                >
                  {loading ? <CircularProgress size={24} /> : 'Send OTP'}
                </Button>
              </Box>
            ) : (
              <Box component="form" onSubmit={handleOtpSubmit}>
                <TextField
                  fullWidth
                  label="OTP"
                  value={otp}
                  onChange={(e) => setOtp(e.target.value)}
                  placeholder="Enter 6-digit OTP"
                  type={showPassword ? 'text' : 'password'}
                  InputProps={{
                    startAdornment: <Lock sx={{ mr: 1, color: 'text.secondary' }} />,
                    endAdornment: (
                      <Button
                        onClick={() => setShowPassword(!showPassword)}
                        sx={{ minWidth: 'auto', p: 0.5 }}
                      >
                        {showPassword ? <VisibilityOff /> : <Visibility />}
                      </Button>
                    ),
                  }}
                  sx={{ mb: 3 }}
                  disabled={loading}
                />

                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  <strong>Demo OTP:</strong> 123456
                </Typography>

                <Button
                  type="submit"
                  fullWidth
                  variant="contained"
                  size="large"
                  disabled={!otp || loading}
                  sx={{ mb: 2 }}
                >
                  {loading ? <CircularProgress size={24} /> : 'Login'}
                </Button>

                <Button
                  fullWidth
                  variant="text"
                  onClick={handleBackToPhone}
                  disabled={loading}
                >
                  Back to Phone Number
                </Button>
              </Box>
            )}
          </CardContent>
        </Card>
      </Box>
    </Container>
  );
};

export default Login;
