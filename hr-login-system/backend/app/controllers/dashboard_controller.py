# ===================================================
# CONTROLADOR DE DASHBOARD
# ===================================================

from fastapi import HTTPException, status, Depends
from datetime import datetime
import logging

from app.services.dashboard_service import dashboard_service
from app.services.department_service import department_service
from app.services.auth_service import auth_service

logger = logging.getLogger(__name__)

class DashboardController:
    """Controlador para operaciones del dashboard"""
    
    @staticmethod
    async def get_dashboard_stats(
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> dict:
        """Obtiene todas las estadísticas para el dashboard principal"""
        try:
            stats = dashboard_service.get_comprehensive_stats()
            
            if not stats:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Error obteniendo estadísticas del dashboard"
                )
            
            return {
                "status": "success",
                "data": stats,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error en dashboard stats: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error interno obteniendo estadísticas"
            )
    
    @staticmethod
    async def get_general_stats(
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> dict:
        """Obtiene estadísticas generales del sistema"""
        try:
            stats = dashboard_service.get_general_stats()
            
            return {
                "status": "success",
                "data": stats,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas generales: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error obteniendo estadísticas generales"
            )
    
    @staticmethod
    async def get_departments_overview(
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> dict:
        """Obtiene resumen de departamentos"""
        try:
            departments = department_service.get_all()
            department_stats = department_service.get_department_stats()
            
            return {
                "status": "success",
                "data": {
                    "departments": departments,
                    "statistics": department_stats
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo resumen de departamentos: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error obteniendo información de departamentos"
            )
    
    @staticmethod
    async def get_salary_analytics(
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> dict:
        """Obtiene análisis de salarios"""
        try:
            salary_distribution = dashboard_service.get_salary_distribution()
            top_earners = dashboard_service.get_top_earners()
            
            return {
                "status": "success",
                "data": {
                    "distribution": salary_distribution,
                    "top_earners": top_earners
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo análisis de salarios: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error obteniendo análisis de salarios"
            )
    
    @staticmethod
    async def get_recent_activity(
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> dict:
        """Obtiene actividad reciente del sistema"""
        try:
            activity = dashboard_service.get_recent_activity()
            
            return {
                "status": "success",
                "data": activity,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo actividad reciente: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error obteniendo actividad reciente"
            )

# Instancia global del controlador
dashboard_controller = DashboardController()
