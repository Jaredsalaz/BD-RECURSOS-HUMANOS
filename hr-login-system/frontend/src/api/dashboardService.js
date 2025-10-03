// ===================================================
// SERVICIOS DE API - DASHBOARD
// Funciones para obtener estadísticas del dashboard
// ===================================================

import { API_ENDPOINTS, apiRequest } from './config';

// 📊 SERVICIO: Obtener estadísticas del dashboard
export const getDashboardStats = async () => {
  return await apiRequest(API_ENDPOINTS.DASHBOARD.STATS, {
    method: 'GET'
  });
};