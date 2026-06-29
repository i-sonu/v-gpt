import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { studentAPI } from '../utils/api';
import './StudentChat.css';

const StudentChat = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => Math.random().toString(36).substring(7));
  const [showReportModal, setShowReportModal] = useState(false);
  const [reportLogId, setReportLogId] = useState(null);
  const [reportMessage, setReportMessage] = useState('');
  const messagesEndRef = useRef(null);
  
  const { user, logout } = useAuth();

  useEffect(() => {
    // Load chat history from localStorage and backend
    loadChatHistory();
  }, []);

  const loadChatHistory = async () => {
    try {
      // Try to load from localStorage first
      const localHistory = localStorage.getItem(`chat_history_${user.id}`);
      
      if (localHistory) {
        const parsed = JSON.parse(localHistory);
        // Ensure all timestamps are Date objects
        const messagesWithDates = parsed.map(msg => ({
          ...msg,
          timestamp: new Date(msg.timestamp)
        }));
        setMessages(messagesWithDates);
      } else {
        // Load from backend
        const response = await studentAPI.getHistory(20);
        const history = response.data.history;
        
        if (history && history.length > 0) {
          // Convert backend format to message format
          const loadedMessages = history.reverse().map(h => [
            {
              type: 'user',
              text: h.question,
              timestamp: new Date(h.timestamp),
            },
            {
              type: 'bot',
              text: h.answer,
              confidence: h.confidence,
              matched: h.matched_qa_id !== null,
              logId: h.id,
              feedbackGiven: h.feedback,
              timestamp: new Date(h.timestamp),
            }
          ]).flat();
          
          setMessages([
            {
              type: 'bot',
              text: `Hello! I'm V-GPT, your college assistant. I can help answer questions about attendance, exams, certificates, and more. What would you like to know?`,
              timestamp: new Date(),
            },
            ...loadedMessages
          ]);
        } else {
          // Add welcome message
          setMessages([
            {
              type: 'bot',
              text: `Hello! I'm V-GPT, your college assistant. I can help answer questions about attendance, exams, certificates, and more. What would you like to know?`,
              timestamp: new Date(),
            },
          ]);
        }
      }
    } catch (error) {
      console.error('Error loading chat history:', error);
      // Add welcome message on error
      setMessages([
        {
          type: 'bot',
          text: `Hello! I'm V-GPT, your college assistant. I can help answer questions about attendance, exams, certificates, and more. What would you like to know?`,
          timestamp: new Date(),
        },
      ]);
    }
  };

  const saveChatHistory = (updatedMessages) => {
    // Save to localStorage
    localStorage.setItem(`chat_history_${user.id}`, JSON.stringify(updatedMessages));
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!input.trim() || loading) return;

    const userMessage = {
      type: 'user',
      text: input,
      timestamp: new Date(),
    };

    const updatedWithUser = [...messages, userMessage];
    setMessages(updatedWithUser);
    saveChatHistory(updatedWithUser);
    setInput('');
    setLoading(true);

    try {
      const response = await studentAPI.askQuestion(input, sessionId);
      const { answer, confidence, matched, log_id, response_time } = response.data;

      const botMessage = {
        type: 'bot',
        text: answer,
        confidence,
        matched,
        logId: log_id,
        responseTime: response_time,
        timestamp: new Date(),
      };

      const updatedWithBot = [...updatedWithUser, botMessage];
      setMessages(updatedWithBot);
      saveChatHistory(updatedWithBot);
    } catch (error) {
      const errorMessage = {
        type: 'bot',
        text: 'Sorry, I encountered an error. Please try again.',
        error: true,
        timestamp: new Date(),
      };
      const updatedWithError = [...updatedWithUser, errorMessage];
      setMessages(updatedWithError);
      saveChatHistory(updatedWithError);
    }

    setLoading(false);
  };

  const handleFeedback = async (logId, feedback) => {
    try {
      await studentAPI.submitFeedback(logId, feedback);
      
      // Update message to show feedback was recorded
      const updated = messages.map((msg) =>
        msg.logId === logId ? { ...msg, feedbackGiven: feedback } : msg
      );
      setMessages(updated);
      saveChatHistory(updated);
    } catch (error) {
      console.error('Error submitting feedback:', error);
    }
  };

  const handleOpenReport = (logId) => {
    setReportLogId(logId);
    setShowReportModal(true);
  };

  const handleSubmitReport = async () => {
    if (!reportLogId) return;

    try {
      await studentAPI.reportAnswer(reportLogId, reportMessage);
      alert('Report submitted successfully. Thank you for your feedback!');
      setShowReportModal(false);
      setReportMessage('');
      setReportLogId(null);
    } catch (error) {
      console.error('Error submitting report:', error);
      alert('Failed to submit report. Please try again.');
    }
  };

  const handleLogout = () => {
    logout();
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <div>
          <h1>V-GPT Chat</h1>
          <p className="user-info">
            {user.email} • {user.department}
          </p>
        </div>
        <button onClick={handleLogout} className="btn btn-secondary">
          Logout
        </button>
      </div>

      <div className="chat-messages">
        {messages.map((message, index) => (
          <div key={index} className={`message ${message.type}`}>
            <div className="message-content">
              <p dangerouslySetInnerHTML={{__html: message.text.replace(/\n/g, '<br>')}}></p>
              
              {message.type === 'bot' && message.confidence && (
                <div className="message-meta">
                  <span className="confidence">
                    Confidence: {(message.confidence * 100).toFixed(0)}%
                  </span>
                  {message.responseTime && (
                    <span className="response-time">
                      {message.responseTime}s
                    </span>
                  )}
                </div>
              )}
              
              {message.type === 'bot' && message.logId && !message.feedbackGiven && (
                <div className="feedback-buttons">
                  <span>Was this helpful?</span>
                  <button
                    onClick={() => handleFeedback(message.logId, 'helpful')}
                    className="btn-feedback btn-helpful"
                  >
                    👍 Yes
                  </button>
                  <button
                    onClick={() => handleFeedback(message.logId, 'not_helpful')}
                    className="btn-feedback btn-not-helpful"
                  >
                    👎 No
                  </button>
                  <button
                    onClick={() => handleOpenReport(message.logId)}
                    className="btn-feedback btn-report"
                  >
                    🚩 Report
                  </button>
                </div>
              )}
              
              {message.feedbackGiven && (
                <div className="feedback-recorded">
                  <span>
                    ✓ Feedback recorded - {message.feedbackGiven === 'helpful' ? 'Helpful' : 'Not helpful'}
                  </span>
                </div>
              )}
            </div>
            <span className="message-time">
              {message.timestamp ? new Date(message.timestamp).toLocaleTimeString([], { 
                hour: '2-digit', 
                minute: '2-digit' 
              }) : 'Just now'}
            </span>
          </div>
        ))}
        
        {loading && (
          <div className="message bot">
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="chat-input-form">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask me anything about college policies, attendance, exams..."
          disabled={loading}
        />
        <button type="submit" disabled={loading || !input.trim()} className="btn btn-primary">
          {loading ? 'Sending...' : 'Ask'}
        </button>
      </form>

      {/* Report Modal */}
      {showReportModal && (
        <div className="modal-overlay" onClick={() => setShowReportModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2>Report Incorrect Answer</h2>
            <p>Please describe what's wrong with this answer:</p>
            
            <textarea
              value={reportMessage}
              onChange={(e) => setReportMessage(e.target.value)}
              placeholder="Enter your message here..."
              rows="5"
              style={{ width: '100%', padding: '10px', marginTop: '10px', borderRadius: '8px', border: '2px solid #e0e0e0' }}
            />
            
            <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
              <button onClick={handleSubmitReport} className="btn btn-primary">
                Submit Report
              </button>
              <button onClick={() => setShowReportModal(false)} className="btn btn-secondary">
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default StudentChat;

