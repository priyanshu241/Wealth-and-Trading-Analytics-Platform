// frontend/src/services/api.js
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth APIs
export const authAPI = {
  register: (data) => api.post('/api/auth/register', data),
  login: (data) => api.post('/api/auth/login/json', data),
  getCurrentUser: () => api.get('/api/auth/me'),
};

// Portfolio APIs
export const portfolioAPI = {
  getHoldings: () => api.get('/api/portfolio/holdings'),
  addHolding: (data) => api.post('/api/portfolio/holdings', data),
  updateHolding: (id, data) => api.put(`/api/portfolio/holdings/${id}`, data),
  deleteHolding: (id) => api.delete(`/api/portfolio/holdings/${id}`),
  syncKotak: () => api.post('/api/portfolio/sync-kotak'),
  getTransactions: () => api.get('/api/portfolio/transactions'),
  addTransaction: (data) => api.post('/api/portfolio/transactions', data),
};

// Analytics APIs
export const analyticsAPI = {
  getDashboard: () => api.get('/api/analytics/dashboard'),
  getPerformanceMetrics: () => api.get('/api/analytics/performance-metrics'),
  getMarketIndices: () => api.get('/api/analytics/market-indices'),
};

// Goals APIs
export const goalsAPI = {
  getGoals: () => api.get('/api/goals'),
  createGoal: (data) => api.post('/api/goals', data),
  updateGoal: (id, data) => api.put(`/api/goals/${id}`, data),
  deleteGoal: (id) => api.delete(`/api/goals/${id}`),
  getGoalProgress: (id) => api.get(`/api/goals/${id}/progress`),
};

// Alerts APIs
export const alertsAPI = {
  getAlerts: (activeOnly = false) => 
    api.get('/api/alerts', { params: { active_only: activeOnly } }),
  createAlert: (data) => api.post('/api/alerts', data),
  updateAlert: (id, data) => api.put(`/api/alerts/${id}`, data),
  deleteAlert: (id) => api.delete(`/api/alerts/${id}`),
};

export default api;