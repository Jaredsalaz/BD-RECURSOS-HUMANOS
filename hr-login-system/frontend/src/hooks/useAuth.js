// ===================================================
// HOOK DE AUTENTICACIÓN
// Custom hook para verificar autenticación en componentes
// ===================================================

import { useEffect } from 'react';
import { isAuthenticated } from '../api/authService';

export const useAuth = () => {
  useEffect(() => {
    const checkAuth = () => {
      if (!isAuthenticated()) {
        console.log('🚫 Sesión no válida - Redirigiendo al login');
        window.location.href = '/';
        return false;
      }
      return true;
    };

    // Verificar inmediatamente al montar el componente
    checkAuth();

    // También verificar cada vez que la página gana foco
    const handleFocus = () => {
      checkAuth();
    };

    window.addEventListener('focus', handleFocus);

    return () => {
      window.removeEventListener('focus', handleFocus);
    };
  }, []);
};

export default useAuth;