import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  getCurrentUser: () => api.get('/auth/me'),
};

export const mediaAPI = {
  upload: (formData) => api.post('/media/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  }),
  preview: (mediaId) => api.get(`/media/preview/${mediaId}`),
  publish: (mediaId) => api.post('/media/publish', { media_id: mediaId }),
  schedule: (mediaId, scheduledAt) => api.post('/media/schedule', {
    media_id: mediaId,
    scheduled_at: scheduledAt,
  }),
  getPublished: () => api.get('/media/published'),
  getErrors: () => api.get('/media/errors'),
  getActivities: () => api.get('/media/activities'),
  retry: (jobId) => api.post(`/media/retry/${jobId}`),
};

export const healthAPI = {
  check: () => api.get('/health'),
};

export default api;
