# ===================================================
# HR LOGIN SYSTEM - MAIN APPLICATION
# FastAPI + PostgreSQL para sistema de Recursos Humanos
# ===================================================

import uvicorn
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime

# Importaciones de la aplicación
from app.core.config import settings
# Usar implementación original de psycopg2 temporalmente
from app.core.database import DatabaseManager
from app.routes.auth_routes_simple import router as auth_router
from app.routes.employee_routes import employee_router
from app.routes.dashboard_routes import dashboard_router

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# ===================================================
# CONFIGURACIÓN DE LA APLICACIÓN
# ===================================================

def create_app() -> FastAPI:
    """Factory para crear la aplicación FastAPI"""
    
    app = FastAPI(
        title=settings.APP_NAME,
        description=settings.APP_DESCRIPTION,
        version=settings.APP_VERSION,
        debug=settings.DEBUG
    )
    
    # Configuración CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Registrar rutas
    app.include_router(auth_router)
    app.include_router(employee_router)
    app.include_router(dashboard_router)
    
    return app

# Crear instancia de la aplicación
app = create_app()

# ===================================================
# ENDPOINTS BÁSICOS
# ===================================================

@app.get("/", summary="Root endpoint")
async def root():
    """Endpoint raíz de la API"""
    return {
        "message": f"🚀 {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "active",
        "timestamp": datetime.utcnow().isoformat(),
        "docs": "/docs",
        "endpoints": {
            "authentication": "/auth",
            "employees": "/employees", 
            "dashboard": "/dashboard"
        }
    }

@app.get("/health", summary="Health check")
async def health_check():
    """Endpoint de verificación de salud del sistema"""
    try:
        # Verificar conexión a la base de datos
        db_status = DatabaseManager.test_connection()
        
        if db_status:
            return {
                "status": "healthy",
                "database": "connected",
                "app_name": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            return JSONResponse(
                status_code=503,
                content={
                    "status": "unhealthy",
                    "database": "disconnected",
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
    except Exception as e:
        logger.error(f"Error en health check: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )

# ===================================================
# MANEJO DE ERRORES GLOBALES
# ===================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Manejador global de excepciones HTTP"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": exc.detail,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Manejador global de excepciones generales"""
    logger.error(f"Error no manejado: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Error interno del servidor",
            "timestamp": datetime.utcnow().isoformat()
        }
    )

# ===================================================
# EVENTOS DE LA APLICACIÓN
# ===================================================

@app.on_event("startup")
async def startup_event():
    """Eventos al iniciar la aplicación"""
    logger.info(f"🚀 Iniciando {settings.APP_NAME} v{settings.APP_VERSION}")
    
    # Verificar conexión a base de datos
    try:
        logger.info("🔗 Intentando conectar a la base de datos PostgreSQL...")
        if DatabaseManager.test_connection():
            logger.info("✅ Conexión a base de datos exitosa")
        else:
            logger.error("❌ Error de conexión a base de datos")
    except Exception as e:
        logger.error(f"❌ Error general en startup: {e}")
    
    logger.info("🌐 Servidor listo para recibir conexiones")

@app.on_event("shutdown")
async def shutdown_event():
    """Eventos al cerrar la aplicación"""
    logger.info("🛑 Cerrando aplicación...")
    # Cerrar conexiones deshabilitado temporalmente
    # try:
    #     DatabaseManager.close_engine()
    #     logger.info("Engine SQLAlchemy cerrado correctamente")
    # except Exception as e:
    #     logger.error(f"Error cerrando conexiones: {e}")

# ===================================================
# PUNTO DE ENTRADA
# ===================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.DEBUG,
        log_level="info"
    )
