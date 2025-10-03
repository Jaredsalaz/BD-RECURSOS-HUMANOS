import React, { useState, useEffect } from 'react';
import './Dashboard.css';
import EmployeeManagement from './EmployeeManagement';
import useAuth from '../hooks/useAuth';

const Dashboard = () => {
  // 🔐 VERIFICACIÓN DE AUTENTICACIÓN
  useAuth();
  
  const [user, setUser] = useState({
    name: 'Steven King',
    role: 'Presidente',
    department: 'Ejecutivo',
    avatar: null
  });

  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [activeMenuItem, setActiveMenuItem] = useState('dashboard');
  const [isDarkMode, setIsDarkMode] = useState(true); // Iniciamos en modo oscuro
  
  const [stats, setStats] = useState([
    { title: 'Total Empleados', value: '1,247', change: '+12%', icon: '👥' },
    { title: 'Departamentos', value: '8', change: '+2', icon: '🏢' },
    { title: 'Nómina Mensual', value: '$847K', change: '+5.2%', icon: '💰' },
    { title: 'Solicitudes Pendientes', value: '23', change: '-8%', icon: '📋' }
  ]);

  // Elementos de navegación del sidebar
  const menuItems = [
    { id: 'dashboard', name: 'Dashboard', icon: '📊', active: true },
    { id: 'employees', name: 'Empleados', icon: '👥', badge: '1,247' },
    { id: 'departments', name: 'Departamentos', icon: '🏢' },
    { id: 'payroll', name: 'Nómina', icon: '💰', badge: 'new' },
    { id: 'recruitment', name: 'Reclutamiento', icon: '🎯' },
    { id: 'performance', name: 'Evaluaciones', icon: '📈' },
    { id: 'training', name: 'Capacitación', icon: '🎓' },
    { id: 'reports', name: 'Reportes', icon: '📋' },
    { id: 'analytics', name: 'Analytics', icon: '🔍', premium: true },
    { id: 'settings', name: 'Configuración', icon: '⚙️' }
  ];

  const [recentActivities] = useState([
    { id: 1, user: 'Jennifer Whalen', action: 'completó la evaluación de desempeño', time: 'Hace 2 horas' },
    { id: 2, user: 'Michael Hartstein', action: 'aprobó 5 solicitudes de vacaciones', time: 'Hace 3 horas' },
    { id: 3, user: 'Alexander Hunold', action: 'actualizó su perfil profesional', time: 'Hace 5 horas' },
    { id: 4, user: 'Eleni Zlotkey', action: 'generó reporte de ventas Q3', time: 'Hace 6 horas' }
  ]);

  useEffect(() => {
    // Animación de entrada para las estadísticas
    const statsElements = document.querySelectorAll('.stat-card');
    statsElements.forEach((element, index) => {
      setTimeout(() => {
        element.classList.add('animate-in');
      }, index * 100);
    });
  }, []);

  const handleLogout = () => {
    // Lógica de logout
    window.location.href = '/login';
  };

  const toggleSidebar = () => {
    setSidebarCollapsed(!sidebarCollapsed);
  };

  const toggleTheme = () => {
    setIsDarkMode(!isDarkMode);
  };

  const handleMenuClick = (menuId) => {
    setActiveMenuItem(menuId);
    // Aquí puedes agregar lógica para cambiar el contenido basado en el menú seleccionado
  };

  // Función para renderizar el contenido principal basado en el menú activo
  const renderMainContent = () => {
    switch (activeMenuItem) {
      case 'employees':
        return <EmployeeManagement />;
      case 'departments':
        return (
          <div className="content-placeholder">
            <h2>Gestión de Departamentos</h2>
            <p>Contenido de departamentos próximamente...</p>
          </div>
        );
      case 'payroll':
        return (
          <div className="content-placeholder">
            <h2>Gestión de Nómina</h2>
            <p>Contenido de nómina próximamente...</p>
          </div>
        );
      case 'recruitment':
        return (
          <div className="content-placeholder">
            <h2>Reclutamiento</h2>
            <p>Contenido de reclutamiento próximamente...</p>
          </div>
        );
      case 'performance':
        return (
          <div className="content-placeholder">
            <h2>Evaluaciones de Desempeño</h2>
            <p>Contenido de evaluaciones próximamente...</p>
          </div>
        );
      case 'training':
        return (
          <div className="content-placeholder">
            <h2>Capacitación</h2>
            <p>Contenido de capacitación próximamente...</p>
          </div>
        );
      case 'reports':
        return (
          <div className="content-placeholder">
            <h2>Reportes</h2>
            <p>Contenido de reportes próximamente...</p>
          </div>
        );
      case 'analytics':
        return (
          <div className="content-placeholder">
            <h2>Analytics</h2>
            <p>Contenido de analytics próximamente...</p>
          </div>
        );
      case 'settings':
        return (
          <div className="content-placeholder">
            <h2>Configuración</h2>
            <p>Contenido de configuración próximamente...</p>
          </div>
        );
      case 'dashboard':
      default:
        return (
          <>
            {/* Welcome Section */}
            <section className="welcome-section">
              <div className="welcome-content">
                <h2>¡Bienvenido de vuelta, {user.name}!</h2>
                <p>Aquí tienes un resumen de la actividad reciente en el sistema de recursos humanos.</p>
              </div>
              <div className="quick-actions">
                <button className="quick-action-btn" onClick={() => handleMenuClick('employees')}>
                  <span className="btn-icon">👥</span>
                  Gestionar Empleados
                </button>
                <button className="quick-action-btn" onClick={() => handleMenuClick('reports')}>
                  <span className="btn-icon">📊</span>
                  Ver Reportes
                </button>
                <button className="quick-action-btn" onClick={() => handleMenuClick('settings')}>
                  <span className="btn-icon">⚙️</span>
                  Configuración
                </button>
              </div>
            </section>

            {/* Stats Grid */}
            <section className="stats-grid">
              {stats.map((stat, index) => (
                <div key={index} className="stat-card">
                  <div className="stat-icon">{stat.icon}</div>
                  <div className="stat-content">
                    <h3>{stat.value}</h3>
                    <p>{stat.title}</p>
                    <span className={`stat-change ${stat.change.includes('+') ? 'positive' : 'negative'}`}>
                      {stat.change}
                    </span>
                  </div>
                </div>
              ))}
            </section>

            {/* Dashboard Grid */}
            <div className="dashboard-grid">
              {/* Recent Activities */}
              <section className="dashboard-card activities-card">
                <h3>Actividad Reciente</h3>
                <div className="activities-list">
                  {recentActivities.map(activity => (
                    <div key={activity.id} className="activity-item">
                      <div className="activity-avatar">
                        <span>{activity.user.split(' ').map(n => n[0]).join('')}</span>
                      </div>
                      <div className="activity-content">
                        <p><strong>{activity.user}</strong> {activity.action}</p>
                        <span className="activity-time">{activity.time}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              {/* Quick Stats Chart */}
              <section className="dashboard-card chart-card">
                <h3>Distribución por Departamento</h3>
                <div className="chart-container">
                  <div className="chart-bar">
                    <div className="bar" style={{height: '80%', background: 'var(--primary-gradient)'}}>
                      <span className="bar-label">Ventas</span>
                      <span className="bar-value">156</span>
                    </div>
                  </div>
                  <div className="chart-bar">
                    <div className="bar" style={{height: '65%', background: 'var(--secondary-gradient)'}}>
                      <span className="bar-label">IT</span>
                      <span className="bar-value">89</span>
                    </div>
                  </div>
                  <div className="chart-bar">
                    <div className="bar" style={{height: '45%', background: 'var(--accent-gradient)'}}>
                      <span className="bar-label">Marketing</span>
                      <span className="bar-value">67</span>
                    </div>
                  </div>
                  <div className="chart-bar">
                    <div className="bar" style={{height: '30%', background: 'var(--luxury-gold)'}}>
                      <span className="bar-label">Admin</span>
                      <span className="bar-value">43</span>
                    </div>
                  </div>
                </div>
              </section>
            </div>
            
            {/* Sección adicional para probar el scroll */}
            <section className="additional-content">
              <div className="dashboard-card">
                <h3>Métricas Avanzadas</h3>
                <div className="metrics-list">
                  <div className="metric-item">
                    <span className="metric-label">Tasa de Retención</span>
                    <span className="metric-value">94.2%</span>
                  </div>
                  <div className="metric-item">
                    <span className="metric-label">Satisfacción Empleados</span>
                    <span className="metric-value">4.8/5</span>
                  </div>
                  <div className="metric-item">
                    <span className="metric-label">Tiempo Promedio de Contratación</span>
                    <span className="metric-value">18 días</span>
                  </div>
                  <div className="metric-item">
                    <span className="metric-label">Eficiencia Operativa</span>
                    <span className="metric-value">87%</span>
                  </div>
                </div>
              </div>
            </section>
          </>
        );
    }
  };

  return (
    <div className={`dashboard-container ${sidebarCollapsed ? 'sidebar-collapsed' : ''} ${isDarkMode ? 'dark-mode' : 'light-mode'}`}>
      {/* Sidebar */}
      <aside className={`sidebar-container ${sidebarCollapsed ? 'collapsed' : ''}`}>
        <div className="sidebar-header">
          <div className="sidebar-logo">
            <div className="logo-icon-sidebar">
              <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                <circle cx="50" cy="50" r="45" stroke="url(#sidebarGradient1)" strokeWidth="3"/>
                <path d="M30 50L45 65L70 35" stroke="url(#sidebarGradient2)" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
                <defs>
                  <linearGradient id="sidebarGradient1" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#667eea" />
                    <stop offset="100%" stopColor="#764ba2" />
                  </linearGradient>
                  <linearGradient id="sidebarGradient2" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#f093fb" />
                    <stop offset="100%" stopColor="#f5576c" />
                  </linearGradient>
                </defs>
              </svg>
            </div>
            {!sidebarCollapsed && (
              <div className="sidebar-brand">
                <h2>HR Crystal</h2>
                <span className="brand-subtitle">Enterprise</span>
              </div>
            )}
          </div>
          <button className="sidebar-toggle" onClick={toggleSidebar}>
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M3 12h18M3 6h18M3 18h18" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            </svg>
          </button>
        </div>

        <nav className="sidebar-nav">
          <div className="nav-section">
            <div className="nav-section-title">
              {!sidebarCollapsed && <span>Principal</span>}
            </div>
            {menuItems.slice(0, 4).map((item) => (
              <button
                key={item.id}
                className={`nav-item ${activeMenuItem === item.id ? 'active' : ''} ${item.premium ? 'premium' : ''}`}
                onClick={() => handleMenuClick(item.id)}
                title={sidebarCollapsed ? item.name : ''}
              >
                <span className="nav-icon">{item.icon}</span>
                {!sidebarCollapsed && (
                  <>
                    <span className="nav-label">{item.name}</span>
                    {item.badge && (
                      <span className={`nav-badge ${item.badge === 'new' ? 'badge-new' : 'badge-count'}`}>
                        {item.badge}
                      </span>
                    )}
                    {item.premium && <span className="premium-star">✨</span>}
                  </>
                )}
              </button>
            ))}
          </div>

          <div className="nav-section">
            <div className="nav-section-title">
              {!sidebarCollapsed && <span>Gestión</span>}
            </div>
            {menuItems.slice(4, 8).map((item) => (
              <button
                key={item.id}
                className={`nav-item ${activeMenuItem === item.id ? 'active' : ''} ${item.premium ? 'premium' : ''}`}
                onClick={() => handleMenuClick(item.id)}
                title={sidebarCollapsed ? item.name : ''}
              >
                <span className="nav-icon">{item.icon}</span>
                {!sidebarCollapsed && (
                  <>
                    <span className="nav-label">{item.name}</span>
                    {item.badge && (
                      <span className={`nav-badge ${item.badge === 'new' ? 'badge-new' : 'badge-count'}`}>
                        {item.badge}
                      </span>
                    )}
                    {item.premium && <span className="premium-star">✨</span>}
                  </>
                )}
              </button>
            ))}
          </div>

          <div className="nav-section">
            <div className="nav-section-title">
              {!sidebarCollapsed && <span>Sistema</span>}
            </div>
            {menuItems.slice(8).map((item) => (
              <button
                key={item.id}
                className={`nav-item ${activeMenuItem === item.id ? 'active' : ''} ${item.premium ? 'premium' : ''}`}
                onClick={() => handleMenuClick(item.id)}
                title={sidebarCollapsed ? item.name : ''}
              >
                <span className="nav-icon">{item.icon}</span>
                {!sidebarCollapsed && (
                  <>
                    <span className="nav-label">{item.name}</span>
                    {item.badge && (
                      <span className={`nav-badge ${item.badge === 'new' ? 'badge-new' : 'badge-count'}`}>
                        {item.badge}
                      </span>
                    )}
                    {item.premium && <span className="premium-star">✨</span>}
                  </>
                )}
              </button>
            ))}
          </div>
        </nav>

        {!sidebarCollapsed && (
          <div className="sidebar-footer">
            <div className="user-profile-sidebar">
              <div className="user-avatar-sidebar">
                <span>{user.name.split(' ').map(n => n[0]).join('')}</span>
              </div>
              <div className="user-info-sidebar">
                <span className="user-name-sidebar">{user.name}</span>
                <span className="user-role-sidebar">{user.role}</span>
              </div>
            </div>
            <button className="logout-sidebar" onClick={handleLogout}>
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </button>
          </div>
        )}
      </aside>

      {/* Main Content Wrapper */}
      <div className="main-content-wrapper">{/* Header */}
      <header className="dashboard-header">
        <div className="header-left">
          <div className="logo-dashboard">
            <div className="logo-icon-dash">
              <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                <circle cx="50" cy="50" r="45" stroke="url(#dashGradient1)" strokeWidth="3"/>
                <path d="M30 50L45 65L70 35" stroke="url(#dashGradient2)" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
                <defs>
                  <linearGradient id="dashGradient1" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#667eea" />
                    <stop offset="100%" stopColor="#764ba2" />
                  </linearGradient>
                  <linearGradient id="dashGradient2" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#f093fb" />
                    <stop offset="100%" stopColor="#f5576c" />
                  </linearGradient>
                </defs>
              </svg>
            </div>
            <h1>HR Enterprise</h1>
          </div>
        </div>
        
        <div className="header-right">
          <div className="theme-toggle-dashboard">
            <button className="theme-toggle-btn" onClick={toggleTheme}>
              <div className="toggle-switch">
                <div className={`toggle-slider ${isDarkMode ? 'dark' : 'light'}`}>
                  <div className="toggle-icon">
                    {isDarkMode ? '🌙' : '☀️'}
                  </div>
                </div>
              </div>
            </button>
          </div>
          <div className="user-info">
            <div className="user-avatar">
              <span>{user.name.split(' ').map(n => n[0]).join('')}</span>
            </div>
            <div className="user-details">
              <span className="user-name">{user.name}</span>
              <span className="user-role">{user.role}</span>
            </div>
            <button className="logout-btn" onClick={handleLogout}>
              <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="dashboard-main">
        <div className="dashboard-content-scroll">
        {renderMainContent()}
        </div>
      </main>
      </div>
    </div>
  );
};

export default Dashboard;
