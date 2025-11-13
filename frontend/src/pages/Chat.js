import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  TextField,
  Button,
  Typography,
  Paper,
  Avatar,
  IconButton,
  CircularProgress,
  Chip,
  Divider,
  Alert,
} from '@mui/material';
import {
  Send,
  Mic,
  Stop,
  SmartToy,
  Person,
  Refresh,
} from '@mui/icons-material';

const Chat = ({ user, sessionId, onSessionId }) => {
  const parseStructuredResponse = (text) => {
    try {
      if (!text || typeof text !== 'string') return null;
      const lines = text.split(/\r?\n/).map(l => l.trim()).filter(Boolean);
      const result = { title: '', keyFigures: [], insights: [], recommendations: [], nextSteps: [] };
      let section = '';
      for (const line of lines) {
        const lower = line.toLowerCase();
        if (lower.startsWith('title:')) { section = 'title'; result.title = line.substring(line.indexOf(':')+1).trim(); continue; }
        if (lower.startsWith('- key figures') || lower.startsWith('key figures')) { section = 'keyFigures'; continue; }
        if (lower.startsWith('- insights') || lower.startsWith('insights')) { section = 'insights'; continue; }
        if (lower.startsWith('- recommendations') || lower.startsWith('recommendations')) { section = 'recommendations'; continue; }
        if (lower.startsWith('- next steps') || lower.startsWith('next steps')) { section = 'nextSteps'; continue; }
        // bullets starting with * or -
        if ((line.startsWith('*') || line.startsWith('-')) && section) {
          const item = line.replace(/^[-*]\s?/, '').trim();
          if (section === 'keyFigures') result.keyFigures.push(item);
          else if (section === 'insights') result.insights.push(item);
          else if (section === 'recommendations') result.recommendations.push(item);
          else if (section === 'nextSteps') result.nextSteps.push(item);
          continue;
        }
      }
      if (!result.title && (result.keyFigures.length+result.insights.length+result.recommendations.length+result.nextSteps.length===0)) return null;
      return result;
    } catch { return null; }
  };
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: `Hello! I'm your AI financial assistant. I can help you with your financial data for user ${user?.phoneNumber || 'Unknown'}. How can I help you today?`,
      sender: 'ai',
      timestamp: new Date(),
    },
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = {
      id: Date.now(),
      text: inputMessage,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);
    setError(null);

    try {
      // Call the backend API
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: user?.phoneNumber || 'test_user',
          message: inputMessage,
          session_id: sessionId || undefined
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      if (data?.status === 'login_required') {
        const loginMsg = {
          id: Date.now() + 1,
          text: `Authentication required. Please open the login page, complete login, and try again. Login URL: ${data.login_url}`,
          sender: 'ai',
          timestamp: new Date(),
        };
        if (data.session_id && typeof onSessionId === 'function') onSessionId(data.session_id);
        setMessages(prev => [...prev, loginMsg]);
      } else {
        const parsed = parseStructuredResponse(data.response);
        const aiResponse = {
          id: Date.now() + 1,
          text: data.response || generateFallbackResponse(inputMessage),
          parsed,
          sender: 'ai',
          timestamp: new Date(),
        };
        setMessages(prev => [...prev, aiResponse]);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      setError('Failed to get AI response. Using fallback response.');
      
      const fallbackResponse = {
        id: Date.now() + 1,
        text: generateFallbackResponse(inputMessage),
        sender: 'ai',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, fallbackResponse]);
    } finally {
      setIsLoading(false);
    }
  };

  const generateFallbackResponse = (userMessage) => {
    // Fallback responses when API is not available
    const lowerMessage = userMessage.toLowerCase();
    
    if (lowerMessage.includes('net worth') || lowerMessage.includes('wealth')) {
      return `Based on your financial data (user: ${user?.phoneNumber}), your current net worth is approximately ₹12,50,000. This represents a 15% increase from last year. Your assets are well-diversified across mutual funds, stocks, and fixed deposits.`;
    } else if (lowerMessage.includes('investment') || lowerMessage.includes('portfolio')) {
      return `Your investment portfolio is performing well with a 12% annual return. I recommend considering increasing your equity allocation to 60% for better long-term growth potential.`;
    } else if (lowerMessage.includes('savings') || lowerMessage.includes('budget')) {
      return `You're saving 23% of your monthly income, which is excellent! To optimize further, consider setting up automatic SIPs and reducing discretionary spending on entertainment by 10%.`;
    } else if (lowerMessage.includes('debt') || lowerMessage.includes('loan')) {
      return `Your debt-to-income ratio is 29%, which is manageable. I suggest prioritizing the high-interest personal loan for early repayment to save on interest costs.`;
    } else {
      return `I can help you with various financial topics including investment advice, budget planning, debt management, and portfolio analysis. What specific area would you like to discuss?`;
    }
  };

  const handleKeyPress = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      handleSendMessage();
    }
  };

  const toggleRecording = () => {
    setIsRecording(!isRecording);
    // Voice recording logic would go here
    alert('Voice recording feature will be implemented soon!');
  };

  const quickQuestions = [
    "What's my net worth?",
    "How are my investments performing?",
    "Give me budget advice",
    "Analyze my portfolio",
  ];

  const handleQuickQuestion = (question) => {
    setInputMessage(question);
  };

  const clearChat = () => {
    setMessages([
      {
        id: Date.now(),
        text: `Hello! I'm your AI financial assistant. I can help you with your financial data for user ${user?.phoneNumber || 'Unknown'}. How can I help you today?`,
        sender: 'ai',
        timestamp: new Date(),
      },
    ]);
  };

  return (
    <Box sx={{ maxWidth: 800, mx: 'auto', height: 'calc(100vh - 200px)', display: 'flex', flexDirection: 'column' }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h4" gutterBottom>
          AI Financial Assistant
        </Typography>
        <Button
          startIcon={<Refresh />}
          onClick={clearChat}
          variant="outlined"
          size="small"
        >
          Clear Chat
        </Button>
      </Box>

      {user && (
        <Typography variant="subtitle1" color="text.secondary" sx={{ mb: 2 }}>
          Chatting with AI for user: {user.phoneNumber}
        </Typography>
      )}

      {error && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      
      {/* Quick Questions */}
      <Box sx={{ mb: 2 }}>
        <Typography variant="subtitle2" gutterBottom>
          Quick Questions:
        </Typography>
        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
          {quickQuestions.map((question, index) => (
            <Chip
              key={index}
              label={question}
              onClick={() => handleQuickQuestion(question)}
              variant="outlined"
              size="small"
              sx={{ cursor: 'pointer' }}
            />
          ))}
        </Box>
      </Box>

      {/* Chat Messages */}
      <Paper 
        sx={{ 
          flexGrow: 1, 
          overflow: 'auto', 
          p: 2, 
          mb: 2,
          backgroundColor: '#f8f9fa',
          maxHeight: 'calc(100vh - 350px)',
        }}
      >
        {messages.map((message) => (
          <Box
            key={message.id}
            sx={{
              display: 'flex',
              justifyContent: message.sender === 'user' ? 'flex-end' : 'flex-start',
              mb: 2,
            }}
          >
            <Box
              sx={{
                display: 'flex',
                alignItems: 'flex-start',
                maxWidth: '70%',
                gap: 1,
              }}
            >
              {message.sender === 'ai' && (
                <Avatar sx={{ bgcolor: 'primary.main', width: 32, height: 32 }}>
                  <SmartToy />
                </Avatar>
              )}
              
              <Card
                sx={{
                  backgroundColor: message.sender === 'user' ? 'primary.main' : 'white',
                  color: message.sender === 'user' ? 'white' : 'text.primary',
                }}
              >
                <CardContent sx={{ py: 1, px: 2 }}>
                  {message.sender === 'ai' && message.parsed ? (
                    <Box>
                      {message.parsed.title ? (
                        <Typography variant="subtitle1" sx={{ fontWeight: 700, mb: 0.5 }}>{message.parsed.title}</Typography>
                      ) : null}
                      {message.parsed.keyFigures?.length ? (
                        <Box sx={{ mb: 1 }}>
                          <Typography variant="caption" sx={{ fontWeight: 700, textTransform: 'uppercase' }}>Key figures</Typography>
                          <ul style={{ margin: '4px 0 0 16px' }}>
                            {message.parsed.keyFigures.map((k, i) => (
                              <li key={i}><Typography variant="body2">{k}</Typography></li>
                            ))}
                          </ul>
                        </Box>
                      ) : null}
                      {message.parsed.insights?.length ? (
                        <Box sx={{ mb: 1 }}>
                          <Typography variant="caption" sx={{ fontWeight: 700, textTransform: 'uppercase' }}>Insights</Typography>
                          <ul style={{ margin: '4px 0 0 16px' }}>
                            {message.parsed.insights.map((k, i) => (
                              <li key={i}><Typography variant="body2">{k}</Typography></li>
                            ))}
                          </ul>
                        </Box>
                      ) : null}
                      {message.parsed.recommendations?.length ? (
                        <Box sx={{ mb: 1 }}>
                          <Typography variant="caption" sx={{ fontWeight: 700, textTransform: 'uppercase' }}>Recommendations</Typography>
                          <ul style={{ margin: '4px 0 0 16px' }}>
                            {message.parsed.recommendations.map((k, i) => (
                              <li key={i}><Typography variant="body2">{k}</Typography></li>
                            ))}
                          </ul>
                        </Box>
                      ) : null}
                      {message.parsed.nextSteps?.length ? (
                        <Box>
                          <Typography variant="caption" sx={{ fontWeight: 700, textTransform: 'uppercase' }}>Next steps</Typography>
                          <ul style={{ margin: '4px 0 0 16px' }}>
                            {message.parsed.nextSteps.map((k, i) => (
                              <li key={i}><Typography variant="body2">{k}</Typography></li>
                            ))}
                          </ul>
                        </Box>
                      ) : null}
                      {!message.parsed.title && !message.parsed.keyFigures?.length && (
                        <Typography variant="body2">{message.text}</Typography>
                      )}
                    </Box>
                  ) : (
                    <Typography variant="body2">
                      {message.text}
                    </Typography>
                  )}
                  <Typography 
                    variant="caption" 
                    sx={{ 
                      opacity: 0.7,
                      display: 'block',
                      mt: 0.5,
                    }}
                  >
                    {message.timestamp.toLocaleTimeString()}
                  </Typography>
                </CardContent>
              </Card>
              
              {message.sender === 'user' && (
                <Avatar sx={{ bgcolor: 'secondary.main', width: 32, height: 32 }}>
                  <Person />
                </Avatar>
              )}
            </Box>
          </Box>
        ))}
        
        {isLoading && (
          <Box sx={{ display: 'flex', justifyContent: 'flex-start', mb: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1 }}>
              <Avatar sx={{ bgcolor: 'primary.main', width: 32, height: 32 }}>
                <SmartToy />
              </Avatar>
              <Card>
                <CardContent sx={{ py: 1, px: 2 }}>
                  <CircularProgress size={20} />
                </CardContent>
              </Card>
            </Box>
          </Box>
        )}
        
        <div ref={messagesEndRef} />
      </Paper>

      {/* Input Area */}
      <Paper sx={{ p: 2 }}>
        <Box sx={{ display: 'flex', gap: 1, alignItems: 'flex-end' }}>
          <TextField
            fullWidth
            multiline
            maxRows={4}
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask me about your finances..."
            variant="outlined"
            size="small"
            disabled={isLoading}
          />
          
          <IconButton
            onClick={toggleRecording}
            color={isRecording ? 'error' : 'primary'}
            disabled={isLoading}
          >
            {isRecording ? <Stop /> : <Mic />}
          </IconButton>
          
          <Button
            variant="contained"
            onClick={handleSendMessage}
            disabled={!inputMessage.trim() || isLoading}
            endIcon={<Send />}
          >
            Send
          </Button>
        </Box>
      </Paper>
    </Box>
  );
};

export default Chat;
