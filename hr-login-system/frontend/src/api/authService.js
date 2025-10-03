// ===================================================
// SERVICIOS DE API - AUTENTICACIÓN
// Funciones para login y manejo de autenticación
// ===================================================

import { API_ENDPOINTS, apiRequest } from './config';

// 🔐 SERVICIO: Login de usuario
export const loginUser = async (credentials) => {
  return await apiRequest(API_ENDPOINTS.AUTH.LOGIN, {
    method: 'POST',
    body: JSON.stringify(credentials),
    requireAuth: false // No requiere token para login
  });
};

// 👤 SERVICIO: Obtener información del usuario actual
export const getCurrentUser = async () => {
  return await apiRequest(API_ENDPOINTS.AUTH.ME, {
    method: 'GET'
  });
};

// 🧹 UTILIDADES DE LOCALSTORAGE
export const clearHRSystemData = () => {
  console.log('🧹 Limpiando datos del sistema HR...');
  
  // Limpiar solo los datos del sistema HR (no tocar otros sistemas)
  const hrKeys = ['authToken', 'user', 'userRole'];
  hrKeys.forEach(key => {
    localStorage.removeItem(key);
  });
  
  console.log('✅ Datos del sistema HR limpiados');
};

export const saveUserData = (loginResponse) => {
  try {
    console.log('💾 Guardando datos del usuario:', loginResponse);
    
    // Limpiar datos previos del HR system
    clearHRSystemData();
    
    // Guardar nuevos datos
    localStorage.setItem('authToken', loginResponse.access_token);
    localStorage.setItem('user', JSON.stringify(loginResponse.user));
    localStorage.setItem('userRole', loginResponse.user.rol);
    
    console.log('✅ Datos guardados correctamente');
    console.log('🔑 Token:', loginResponse.access_token.substring(0, 20) + '...');
    console.log('👤 Usuario:', loginResponse.user.username);
    console.log('🎭 Rol:', loginResponse.user.rol);
    
  } catch (error) {
    console.error('❌ Error guardando datos del usuario:', error);
  }
};

export const logout = () => {
  console.log('👋 Cerrando sesión...');
  clearHRSystemData();
  // Redirigir al login
  window.location.href = '/';
};

// 🔒 VERIFICAR SI EL USUARIO ESTÁ AUTENTICADO
export const isAuthenticated = () => {
  const token = localStorage.getItem('authToken');
  const user = localStorage.getItem('user');
  
  if (!token || !user) {
    return false;
  }
  
  try {
    // Verificar si el token no está expirado
    const payload = JSON.parse(atob(token.split('.')[1]));
    const currentTime = Math.floor(Date.now() / 1000);
    
    if (payload.exp < currentTime) {
      console.log('⏰ Token expirado');
      clearHRSystemData();
      return false;
    }
    
    return true;
  } catch (error) {
    console.error('❌ Error verificando token:', error);
    clearHRSystemData();
    return false;
  }
};