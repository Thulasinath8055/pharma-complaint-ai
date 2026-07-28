/**
 * API Service Layer.
 * Centralizes all HTTP calls to the FastAPI backend.
 * Using a service layer means if the base URL changes, you edit ONE file.
 */

import axios from 'axios';

// Create a pre-configured Axios instance
const api = axios.create({
  baseURL: 'http://localhost:8000',  // Our FastAPI backend
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,  // 30 seconds — document uploads can take time
});

// ==================== COMPLAINT ENDPOINTS ====================
export const createComplaint = (data) => api.post('/complaints/', data);
export const getComplaint = (id) => api.get(`/complaints/${id}`);
export const updateComplaint = (id, data) => api.patch(`/complaints/${id}`, data);
export const listComplaints = (params) => api.get('/complaints/', { params });

// ==================== AI CHAT ENDPOINTS ====================
export const sendChat = (data) => api.post('/chat/', data);

export const uploadDocument = (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  return api.post('/upload/', formData, {
    headers: {
      // Axios sets this automatically for FormData, but being explicit is safer
      'Content-Type': 'multipart/form-data',
    },
  });
};