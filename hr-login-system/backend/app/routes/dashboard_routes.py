# ===================================================
# RUTAS DE DASHBOARD
# ===================================================

from fastapi import APIRouter
from app.controllers.dashboard_controller import dashboard_controller

# Router para dashboard
dashboard_router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
    responses={404: {"description": "Not found"}}
)

@dashboard_router.get("/stats",
                     summary="Estadísticas del dashboard",
                     description="Obtiene todas las estadísticas para el dashboard principal")
async def get_dashboard_stats():
    """Obtiene estadísticas completas del dashboard"""
    return await dashboard_controller.get_dashboard_stats()

@dashboard_router.get("/general",
                     summary="Estadísticas generales",
                     description="Obtiene estadísticas generales del sistema")
async def get_general_stats():
    """Obtiene estadísticas generales"""
    return await dashboard_controller.get_general_stats()

@dashboard_router.get("/departments",
                     summary="Resumen de departamentos",
                     description="Obtiene resumen y estadísticas de departamentos")
async def get_departments_overview():
    """Obtiene resumen de departamentos"""
    return await dashboard_controller.get_departments_overview()

@dashboard_router.get("/salary-analytics",
                     summary="Análisis de salarios",
                     description="Obtiene distribución de salarios y top empleados")
async def get_salary_analytics():
    """Obtiene análisis de salarios"""
    return await dashboard_controller.get_salary_analytics()

@dashboard_router.get("/activity",
                     summary="Actividad reciente",
                     description="Obtiene actividad reciente del sistema")
async def get_recent_activity():
    """Obtiene actividad reciente"""
    return await dashboard_controller.get_recent_activity()
