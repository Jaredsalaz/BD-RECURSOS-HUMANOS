// ===================================================
// CONFIGURACIÓN DE API
// Configuración centralizada para todas las llamadas al backend
// ===================================================

// 🔧 CONFIGURACIÓN BASE DEL API
export const API_CONFIG = {
  // URL base del backend (cambiar aquí cambia TODAS las APIs)
  BASE_URL: 'http://localhost:8001',
  
  // Configuración de timeouts
  TIMEOUT: 10000, // 10 segundos
  
  // Headers por defecto
  DEFAULT_HEADERS: {
    'Content-Type': 'application/json',
  }
};

// 🚀 ENDPOINTS DE LA API
export const API_ENDPOINTS = {
  // Auth endpoints (con prefix /api/auth)
  AUTH: {
    LOGIN: '/api/auth/login',
    ME: '/api/auth/me',
  },
  
  // Employee endpoints (con prefix /employees)
  EMPLOYEES: {
    LIST: '/employees/',
    CREATE: '/employees/',
    UPDATE: (id) => `/employees/${id}`,
    DELETE: (id) => `/employees/${id}`,
    GET_BY_ID: (id) => `/employees/${id}`,
    DEPARTMENTS: '/employees/data/departments',
    JOBS: '/employees/data/jobs',
  },
  
  // Dashboard endpoints
  DASHBOARD: {
    STATS: '/dashboard/stats',
  }
};

// 🔗 FUNCIÓN HELPER PARA CONSTRUIR URLs COMPLETAS
export const getApiUrl = (endpoint) => {
  return `${API_CONFIG.BASE_URL}${endpoint}`;
};

// 🔒 FUNCIÓN HELPER PARA HEADERS CON TOKEN
export const getAuthHeaders = (includeAuth = true) => {
  const headers = { ...API_CONFIG.DEFAULT_HEADERS };
  
  if (includeAuth) {
    const token = localStorage.getItem('authToken');
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
  }
  
  return headers;
};

// 📝 FUNCIÓN HELPER PARA REQUESTS CON CONFIGURACIÓN ESTÁNDAR
export const apiRequest = async (endpoint, options = {}) => {
  const url = getApiUrl(endpoint);
  const config = {
    headers: getAuthHeaders(options.requireAuth !== false),
    ...options
  };
  
  try {
    const response = await fetch(url, config);
    return response;
  } catch (error) {
    console.error(`Error en API request a ${url}:`, error);
    throw error;
  }
};