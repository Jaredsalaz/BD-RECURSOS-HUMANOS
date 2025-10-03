// ===================================================
// SERVICIOS DE API - EMPLEADOS
// Funciones para interactuar con la API de empleados
// ===================================================

import { API_ENDPOINTS, apiRequest, getApiUrl, getAuthHeaders } from './config';

// 📋 SERVICIO: Obtener lista de empleados con filtros
export const getEmployees = async (params = {}) => {
  const url = new URL(getApiUrl(API_ENDPOINTS.EMPLOYEES.LIST));
  
  // Agregar parámetros de consulta
  if (params.search) url.searchParams.append('search', params.search);
  if (params.department_id && params.department_id !== 'all') {
    url.searchParams.append('department_id', params.department_id);
  }
  if (params.sort_field && params.sort_direction) {
    url.searchParams.append('sort_field', params.sort_field);
    url.searchParams.append('sort_direction', params.sort_direction);
  }
  if (params.limit) url.searchParams.append('limit', params.limit);
  if (params.skip !== undefined) url.searchParams.append('skip', params.skip);
  
  const response = await fetch(url.toString(), {
    method: 'GET',
    headers: getAuthHeaders(true)
  });
  
  return response;
};

// 👤 SERVICIO: Obtener empleado por ID
export const getEmployeeById = async (employeeId) => {
  return await apiRequest(API_ENDPOINTS.EMPLOYEES.GET_BY_ID(employeeId), {
    method: 'GET'
  });
};

// ➕ SERVICIO: Crear nuevo empleado
export const createEmployee = async (employeeData) => {
  return await apiRequest(API_ENDPOINTS.EMPLOYEES.CREATE, {
    method: 'POST',
    body: JSON.stringify(employeeData)
  });
};

// ✏️ SERVICIO: Actualizar empleado existente
export const updateEmployee = async (employeeId, employeeData) => {
  return await apiRequest(API_ENDPOINTS.EMPLOYEES.UPDATE(employeeId), {
    method: 'PUT',
    body: JSON.stringify(employeeData)
  });
};

// 🗑️ SERVICIO: Eliminar empleado
export const deleteEmployee = async (employeeId) => {
  return await apiRequest(API_ENDPOINTS.EMPLOYEES.DELETE(employeeId), {
    method: 'DELETE'
  });
};

// 🏢 SERVICIO: Obtener lista de departamentos
export const getDepartments = async () => {
  return await apiRequest(API_ENDPOINTS.EMPLOYEES.DEPARTMENTS, {
    method: 'GET'
  });
};

// 💼 SERVICIO: Obtener lista de trabajos
export const getJobs = async () => {
  return await apiRequest(API_ENDPOINTS.EMPLOYEES.JOBS, {
    method: 'GET'
  });
};