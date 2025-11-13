import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Switch,
  FormControlLabel,
  Divider,
  Button,
  TextField,
  Grid,
  Chip,
  Alert,
} from '@mui/material';
import {
  Notifications,
  Security,
  Visibility,
  DataUsage,
  AccountCircle,
  Phone,
} from '@mui/icons-material';

const Settings = ({ user }) => {
  const [settings, setSettings] = useState({
    aiInsights: true,
    dataEncryption: true,
    voiceCommands: false,
    financialAlerts: true,
    portfolioUpdates: true,
    marketNews: false,
    emailNotifications: true,
    smsNotifications: false,
  });

  const [saved, setSaved] = useState(false);

  const handleSettingChange = (setting) => (event) => {
    setSettings(prev => ({
      ...prev,
      [setting]: event.target.checked
    }));
    setSaved(false);
  };

  const handleSave = () => {
    // In a real app, this would save to backend
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Settings
      </Typography>

      {user && (
        <Typography variant="subtitle1" color="text.secondary" sx={{ mb: 3 }}>
          Settings for user: {user.phoneNumber}
        </Typography>
      )}

      {saved && (
        <Alert severity="success" sx={{ mb: 2 }}>
          Settings saved successfully!
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* User Information */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <AccountCircle sx={{ mr: 1, verticalAlign: 'middle' }} />
                User Information
              </Typography>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Phone Number
                </Typography>
                <Chip 
                  icon={<Phone />}
                  label={user?.phoneNumber || 'Unknown'}
                  variant="outlined"
                  sx={{ mt: 1 }}
                />
              </Box>

              <TextField
                fullWidth
                label="Display Name"
                defaultValue="User"
                sx={{ mb: 2 }}
              />

              <TextField
                fullWidth
                label="Email (Optional)"
                type="email"
                placeholder="user@example.com"
                sx={{ mb: 2 }}
              />
            </CardContent>
          </Card>
        </Grid>

        {/* Privacy & Security */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <Security sx={{ mr: 1, verticalAlign: 'middle' }} />
                Privacy & Security
              </Typography>
              
              <FormControlLabel
                control={
                  <Switch 
                    checked={settings.dataEncryption}
                    onChange={handleSettingChange('dataEncryption')}
                  />
                }
                label="Data encryption"
                sx={{ mb: 1 }}
              />
              
              <FormControlLabel
                control={
                  <Switch 
                    checked={settings.aiInsights}
                    onChange={handleSettingChange('aiInsights')}
                  />
                }
                label="Enable AI insights"
                sx={{ mb: 1 }}
              />
              
              <FormControlLabel
                control={
                  <Switch 
                    checked={settings.voiceCommands}
                    onChange={handleSettingChange('voiceCommands')}
                  />
                }
                label="Voice commands"
                sx={{ mb: 1 }}
              />

              <FormControlLabel
                control={
                  <Switch 
                    checked={settings.visibility}
                    onChange={handleSettingChange('visibility')}
                  />
                }
                label="Profile visibility"
                sx={{ mb: 1 }}
              />
            </CardContent>
          </Card>
        </Grid>

        {/* Notifications */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <Notifications sx={{ mr: 1, verticalAlign: 'middle' }} />
                Notifications
              </Typography>
              
              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <Typography variant="subtitle2" gutterBottom>
                    Financial Alerts
                  </Typography>
                  
                  <FormControlLabel
                    control={
                      <Switch 
                        checked={settings.financialAlerts}
                        onChange={handleSettingChange('financialAlerts')}
                      />
                    }
                    label="Financial alerts"
                    sx={{ mb: 1 }}
                  />
                  
                  <FormControlLabel
                    control={
                      <Switch 
                        checked={settings.portfolioUpdates}
                        onChange={handleSettingChange('portfolioUpdates')}
                      />
                    }
                    label="Portfolio updates"
                    sx={{ mb: 1 }}
                  />
                  
                  <FormControlLabel
                    control={
                      <Switch 
                        checked={settings.marketNews}
                        onChange={handleSettingChange('marketNews')}
                      />
                    }
                    label="Market news"
                    sx={{ mb: 1 }}
                  />
                </Grid>

                <Grid item xs={12} md={6}>
                  <Typography variant="subtitle2" gutterBottom>
                    Notification Channels
                  </Typography>
                  
                  <FormControlLabel
                    control={
                      <Switch 
                        checked={settings.emailNotifications}
                        onChange={handleSettingChange('emailNotifications')}
                      />
                    }
                    label="Email notifications"
                    sx={{ mb: 1 }}
                  />
                  
                  <FormControlLabel
                    control={
                      <Switch 
                        checked={settings.smsNotifications}
                        onChange={handleSettingChange('smsNotifications')}
                      />
                    }
                    label="SMS notifications"
                    sx={{ mb: 1 }}
                  />
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Data & Usage */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <DataUsage sx={{ mr: 1, verticalAlign: 'middle' }} />
                Data & Usage
              </Typography>
              
              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Data Usage
                  </Typography>
                  <Typography variant="body2">
                    • Last sync: {new Date().toLocaleString()}
                  </Typography>
                  <Typography variant="body2">
                    • Connected accounts: 3
                  </Typography>
                  <Typography variant="body2">
                    • Data points: 1,247
                  </Typography>
                </Grid>

                <Grid item xs={12} md={6}>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Actions
                  </Typography>
                  <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                    <Button variant="outlined" size="small">
                      Export Data
                    </Button>
                    <Button variant="outlined" size="small" color="warning">
                      Clear Cache
                    </Button>
                    <Button variant="outlined" size="small" color="error">
                      Delete Account
                    </Button>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Save Button */}
        <Grid item xs={12}>
          <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2 }}>
            <Button variant="outlined">
              Reset to Defaults
            </Button>
            <Button 
              variant="contained" 
              onClick={handleSave}
              disabled={saved}
            >
              Save Settings
            </Button>
          </Box>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Settings;
