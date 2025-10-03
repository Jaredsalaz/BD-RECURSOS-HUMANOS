# ===================================================
# CONFIGURACIÓN DE LA APLICACIÓN
# ===================================================

import os
from typing import Optional

class Settings:
    """Configuración de la aplicación"""
    
    # API
    APP_NAME: str = "HR Login System API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "API para autenticación de empleados en el sistema de Recursos Humanos"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "hr-secret-key-2025-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    
    # Database URL configuration (simple like your example)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:Neymar18*@localhost:5432/Recursos-Humanos")
    
    # Para debugging - log the database URL
    print(f"🔍 DATABASE_URL from env: {DATABASE_URL}")
    
    # Individual database components for fallback
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_NAME: str = os.getenv("DB_NAME", "Recursos-Humanos")
    DB_USER: str = os.getenv("DB_USER", "postgres")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "Neymar18*")
    DB_PORT: str = os.getenv("DB_PORT", "5432")
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Demo
    DEMO_PASSWORD: str = "123456"  # Contraseña para demo
    
    @property
    def database_config(self) -> dict:
        """Configuración de conexión a base de datos (simple)"""
        return {
            "host": self.DB_HOST,
            "database": self.DB_NAME,
            "user": self.DB_USER,
            "password": self.DB_PASSWORD,
            "port": self.DB_PORT
        }

# Instancia global de configuración
settings = Settings()
