// frontend/src/stores/api.ts
import { DEBUG } from '@/config/constants';
import axios, { type AxiosRequestConfig, type AxiosError } from 'axios';
import { requestLogger, responseLogger } from 'axios-logger';

/**
 * Axios instance configured for API communication with Django backend
 */

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

if (DEBUG) {
  // Apply the third-party interceptors to your API instance
  api.interceptors.request.use(requestLogger);
  api.interceptors.response.use(responseLogger);
}

/**
 * Request interceptor to add authentication token if available
 */
api.interceptors.request.use(
  (config: AxiosRequestConfig) => {
    const token = localStorage.getItem('token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error: AxiosError) => {
    return Promise.reject(error);
  }
);

/**
 * Response interceptor for centralized error handling
 */
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export default api;