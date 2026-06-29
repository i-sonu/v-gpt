import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Student API
export const studentAPI = {
  register: (email, password, department) => 
    api.post('/student/register', { email, password, department }),
  
  login: (email, password) => 
    api.post('/student/login', { email, password }),
  
  askQuestion: (question, sessionId = null) => 
    api.post('/student/ask', { question, session_id: sessionId }),
  
  submitFeedback: (logId, feedback) => 
    api.post('/student/feedback', { log_id: logId, feedback }),
  
  getProfile: () => 
    api.get('/student/profile'),
  
  getHistory: (limit = 50) => 
    api.get('/student/history', { params: { limit } }),
  
  reportAnswer: (logId, message) => 
    api.post('/student/report', { log_id: logId, message }),
};

// Admin API
export const adminAPI = {
  login: (email, password) => 
    api.post('/admin/login', { email, password }),
  
  getDashboard: (department = null) => 
    api.get('/admin/dashboard', { params: { department } }),
  
  getQAPairs: (department = null) => 
    api.get('/admin/qa', { params: { department } }),
  
  createQA: (question, answer, department, designation, tags) => 
    api.post('/admin/qa', { question, answer, department, designation, tags }),
  
  getQA: (qaId) => 
    api.get(`/admin/qa/${qaId}`),
  
  updateQA: (qaId, data) => 
    api.put(`/admin/qa/${qaId}`, data),
  
  deleteQA: (qaId) => 
    api.delete(`/admin/qa/${qaId}`),
  
  getUnanswered: (limit = 100) => 
    api.get('/admin/unanswered', { params: { limit } }),
  
  getNotHelpful: (limit = 100) => 
    api.get('/admin/not-helpful', { params: { limit } }),
  
  getTrends: (days = 7) => 
    api.get('/admin/analytics/trends', { params: { days } }),
  
  rebuildEmbeddings: () => 
    api.post('/admin/rebuild-embeddings'),
  
  getReports: (status = null) => 
    api.get('/admin/reports', { params: { status } }),
  
  updateReportStatus: (reportId, status) => 
    api.put(`/admin/reports/${reportId}`, { status }),
};

// Health check
export const healthCheck = () => 
  api.get('/health');

export default api;

