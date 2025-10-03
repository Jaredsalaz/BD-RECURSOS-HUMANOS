import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import Switch from './Switch';
import './PremiumLogin.css';
import { loginUser, saveUserData, clearHRSystemData } from '../api/authService';

const PremiumLogin = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    email: '',
    password: ''
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isVisible, setIsVisible] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });
  const containerRef = useRef(null);
  const floatingElementsRef = useRef([]);

  useEffect(() => {
    setIsVisible(true);
    
    // Limpiar localStorage de otras aplicaciones
    clearHRSystemData();
    
    // Detectar preferencia del sistema y establecer tema inicial
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    setIsDarkMode(prefersDark);
    
    // Mouse movement tracking para efectos parallax
    const handleMouseMove = (e) => {
      if (containerRef.current) {
        const rect = containerRef.current.getBoundingClientRect();
        setMousePosition({
          x: (e.clientX - rect.left) / rect.width,
          y: (e.clientY - rect.top) / rect.height
        });
      }
    };
    
    // Crear elementos flotantes dinámicos
    const createFloatingElements = () => {
      const elements = [];
      for (let i = 0; i < 20; i++) {
        elements.push({
          id: i,
          x: Math.random() * 100,
          y: Math.random() * 100,
          size: Math.random() * 60 + 20,
          speed: Math.random() * 0.5 + 0.1,
          opacity: Math.random() * 0.3 + 0.1,
          direction: Math.random() * Math.PI * 2
        });
      }
      floatingElementsRef.current = elements;
    };
    
    createFloatingElements();
    document.addEventListener('mousemove', handleMouseMove);
    
    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
    };
  }, []);
  
  // Alternar modo oscuro/claro
  const toggleTheme = () => {
    setIsDarkMode(!isDarkMode);
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    
    try {
      // 🚀 Usar servicio centralizado
      const response = await loginUser({
        email: formData.email,
        password: formData.password
      });

      const data = await response.json();

      if (response.ok) {
        // 🧹 Limpiar datos previos y guardar nuevos datos
        saveUserData(data);
        
        console.log('Login exitoso:', data);
        // Redirigir al dashboard después del login exitoso
        navigate('/dashboard');
      } else {
        setError(data.detail || 'Error al iniciar sesión');
      }
    } catch (error) {
      console.error('Error de conexión:', error);
      setError('Error de conexión. Verifica que el servidor esté funcionando.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div 
      ref={containerRef}
      className={`ultra-premium-container ${isDarkMode ? 'dark-mode' : 'light-mode'} ${isVisible ? 'visible' : ''}`}
      style={{
        '--mouse-x': mousePosition.x,
        '--mouse-y': mousePosition.y
      }}
    >
      {/* Fondo dinámico con efectos de cristal */}
      <div className="dynamic-background">
        {/* Mesh gradient animado */}
        <div className="mesh-gradient"></div>
        
        {/* Elementos flotantes dinámicos */}
        <div className="floating-elements">
          {floatingElementsRef.current.map((element) => (
            <div
              key={element.id}
              className="floating-orb"
              style={{
                left: `${element.x}%`,
                top: `${element.y}%`,
                width: `${element.size}px`,
                height: `${element.size}px`,
                opacity: element.opacity,
                animationDelay: `${element.id * 0.5}s`,
                animationDuration: `${8 + element.speed * 10}s`
              }}
            />
          ))}
        </div>
        
        {/* Ondas de cristal */}
        <div className="crystal-waves">
          <div className="wave-layer wave-1"></div>
          <div className="wave-layer wave-2"></div>
          <div className="wave-layer wave-3"></div>
        </div>
      </div>

      {/* Botón de cambio de tema mejorado */}
      <div className="theme-toggle-container">
        <Switch isDarkMode={isDarkMode} onToggle={toggleTheme} />
      </div>

      {/* Contenedor principal con efecto de cristal */}
      <div className="glass-container">
        {/* Panel de bienvenida con efectos holográficos */}
        <div className="welcome-panel">
          <div className="holographic-border"></div>
          <div className="panel-content">
            <div className="brand-section">
              <div className="logo-container">
                <div className="logo-hologram">
                  <svg viewBox="0 0 120 120" className="logo-svg">
                    <defs>
                      <linearGradient id="logoGrad1" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stopColor="var(--accent-primary)" />
                        <stop offset="100%" stopColor="var(--accent-secondary)" />
                      </linearGradient>
                      <filter id="glow">
                        <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
                        <feMerge> 
                          <feMergeNode in="coloredBlur"/>
                          <feMergeNode in="SourceGraphic"/>
                        </feMerge>
                      </filter>
                    </defs>
                    <circle cx="60" cy="60" r="50" stroke="url(#logoGrad1)" strokeWidth="3" fill="none" filter="url(#glow)"/>
                    <polygon points="45,60 55,75 85,45" stroke="url(#logoGrad1)" strokeWidth="4" fill="none" strokeLinecap="round" strokeLinejoin="round" filter="url(#glow)"/>
                    <circle cx="60" cy="60" r="25" stroke="url(#logoGrad1)" strokeWidth="1" fill="none" opacity="0.3"/>
                  </svg>
                </div>
                <h1 className="brand-title">HR Crystal</h1>
                <p className="brand-subtitle">Plataforma de Recursos Humanos Nueva Generación</p>
              </div>
              
              <div className="feature-showcase">
                <div className="feature-card">
                  <div className="feature-icon">🚀</div>
                  <span>Ultra-fast Performance</span>
                </div>
                <div className="feature-card">
                  <div className="feature-icon">�</div>
                  <span>AI-Powered Analytics</span>
                </div>
                <div className="feature-card">
                  <div className="feature-icon">�</div>
                  <span>Enterprise Security</span>
                </div>
                <div className="feature-card">
                  <div className="feature-icon">�</div>
                  <span>Beautiful Interface</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Panel de login con cristal */}
        <div className="login-panel">
          <div className="glass-morphism">
            <div className="panel-header">
              <h2 className="login-title">Bienvenido de Vuelta</h2>
              <p className="login-subtitle">Inicia sesión en tu cuenta para continuar</p>
            </div>

            <form onSubmit={handleSubmit} className="crystal-form">
              {error && (
                <div className="error-message" style={{
                  background: 'rgba(239, 68, 68, 0.1)',
                  border: '1px solid rgba(239, 68, 68, 0.3)',
                  borderRadius: '12px',
                  padding: '12px',
                  marginBottom: '20px',
                  color: '#ef4444',
                  fontSize: '0.9rem',
                  textAlign: 'center',
                  backdropFilter: 'blur(10px)'
                }}>
                  {error}
                </div>
              )}
              
              <div className="input-constellation">
                <div className="floating-input">
                  <div className="input-field">
                    <div className="field-icon">
                      <svg viewBox="0 0 24 24" fill="none">
                        <path d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" stroke="currentColor" strokeWidth="2"/>
                      </svg>
                    </div>
                    <input
                      type="email"
                      name="email"
                      value={formData.email}
                      onChange={handleInputChange}
                      placeholder="Ingresa tu correo electrónico"
                      required
                      className="crystal-input"
                    />
                    <div className="field-border"></div>
                    <div className="field-glow"></div>
                  </div>
                  <label className="floating-label">Correo Electrónico</label>
                </div>

                <div className="floating-input">
                  <div className="input-field">
                    <div className="field-icon">
                      <svg viewBox="0 0 24 24" fill="none">
                        <rect x="3" y="11" width="18" height="11" rx="2" ry="2" stroke="currentColor" strokeWidth="2"/>
                        <path d="M7 11V7a5 5 0 0110 0v4" stroke="currentColor" strokeWidth="2"/>
                      </svg>
                    </div>
                    <input
                      type={showPassword ? "text" : "password"}
                      name="password"
                      value={formData.password}
                      onChange={handleInputChange}
                      placeholder="Ingresa tu contraseña"
                      required
                      className="crystal-input"
                    />
                    <button
                      type="button"
                      className="password-toggle"
                      onClick={() => setShowPassword(!showPassword)}
                    >
                      {showPassword ? (
                        <svg viewBox="0 0 24 24" fill="none">
                          <path d="M17.94 17.94A10.07 10.07 0 0112 20c-7 0-11-8-11-8a18.45 18.45 0 015.06-5.94M9.9 4.24A9.12 9.12 0 0112 4c7 0 11 8 11 8a18.5 18.5 0 01-2.16 3.19m-6.72-1.07a3 3 0 11-4.24-4.24" stroke="currentColor" strokeWidth="2"/>
                          <line x1="1" y1="1" x2="23" y2="23" stroke="currentColor" strokeWidth="2"/>
                        </svg>
                      ) : (
                        <svg viewBox="0 0 24 24" fill="none">
                          <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" stroke="currentColor" strokeWidth="2"/>
                          <circle cx="12" cy="12" r="3" stroke="currentColor" strokeWidth="2"/>
                        </svg>
                      )}
                    </button>
                    <div className="field-border"></div>
                    <div className="field-glow"></div>
                  </div>
                  <label className="floating-label">Contraseña</label>
                </div>
              </div>

              <div className="form-utilities">
                <label className="crystal-checkbox">
                  <input type="checkbox" />
                  <span className="checkmark-crystal">
                    <svg viewBox="0 0 24 24" fill="none">
                      <polyline points="20 6 9 17 4 12" stroke="currentColor" strokeWidth="3"/>
                    </svg>
                  </span>
                  Recordarme
                </label>
                <a href="#" className="forgot-link">¿Olvidaste tu contraseña?</a>
              </div>

              <button 
                type="submit" 
                className={`crystal-button ${isLoading ? 'loading' : ''}`} 
                disabled={isLoading}
              >
                <div className="button-content">
                  {isLoading ? (
                    <>
                      <div className="loading-crystal">
                        <div className="crystal-spinner"></div>
                      </div>
                      <span>Iniciando sesión...</span>
                    </>
                  ) : (
                    <>
                      <span>Iniciar Sesión</span>
                      <svg viewBox="0 0 24 24" fill="none" className="button-arrow">
                        <path d="M5 12h14M12 5l7 7-7 7" stroke="currentColor" strokeWidth="2"/>
                      </svg>
                    </>
                  )}
                </div>
                <div className="button-ripple"></div>
              </button>
            </form>

            <div className="separator">
              <span>o continuar con</span>
            </div>

            <div className="social-login-grid">
              <button className="social-crystal-btn google-btn">
                <svg viewBox="0 0 24 24" className="social-icon">
                  <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                  <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                  <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                  <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
                </svg>
                Google
              </button>
              
              <button className="social-crystal-btn apple-btn">
                <svg viewBox="0 0 24 24" className="social-icon">
                  <path fill="currentColor" d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M13 3.5c.73-.83 1.94-1.46 2.94-1.5.13 1.17-.34 2.35-1.04 3.19-.69.85-1.83 1.51-2.95 1.42-.15-1.15.41-2.35 1.05-3.11z"/>
                </svg>
                Apple
              </button>
            </div>

            <div className="signup-prompt">
              <p>¿No tienes una cuenta? <a href="#" className="signup-link">Crea una aquí</a></p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PremiumLogin;
