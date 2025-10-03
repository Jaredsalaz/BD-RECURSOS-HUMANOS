# ===================================================
# SERVICIO DE DASHBOARD Y ANALÍTICAS
# ===================================================

from typing import Dict, List
import logging
from datetime import datetime, timedelta

from app.core.database import DatabaseManager

logger = logging.getLogger(__name__)

class DashboardService:
    """Servicio para estadísticas y datos del dashboard"""
    
    @staticmethod
    def get_general_stats() -> Dict:
        """Obtiene estadísticas generales del sistema"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                stats = {}
                
                # Total empleados
                cursor.execute("SELECT COUNT(*) as total FROM empleados")
                stats['total_empleados'] = cursor.fetchone()['total']
                
                # Total departamentos
                cursor.execute("SELECT COUNT(*) as total FROM departamentos")
                stats['total_departamentos'] = cursor.fetchone()['total']
                
                # Nómina total
                cursor.execute("SELECT COALESCE(SUM(salario), 0) as total FROM empleados WHERE salario IS NOT NULL")
                stats['nomina_total'] = float(cursor.fetchone()['total'])
                
                # Salario promedio
                cursor.execute("SELECT COALESCE(AVG(salario), 0) as promedio FROM empleados WHERE salario IS NOT NULL")
                stats['salario_promedio'] = float(cursor.fetchone()['promedio'])
                
                # Total trabajos/puestos
                cursor.execute("SELECT COUNT(*) as total FROM trabajos")
                stats['total_trabajos'] = cursor.fetchone()['total']
                
                return stats
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas generales: {e}")
            return {}
    
    @staticmethod
    def get_employees_by_department() -> List[Dict]:
        """Obtiene distribución de empleados por departamento"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        d.nombre_departamento,
                        COUNT(e.id_empleado) as cantidad,
                        COALESCE(AVG(e.salario), 0) as salario_promedio,
                        COALESCE(SUM(e.salario), 0) as nomina_departamento,
                        ROUND(
                            (COUNT(e.id_empleado) * 100.0 / (SELECT COUNT(*) FROM empleados)), 2
                        ) as porcentaje
                    FROM departamentos d
                    LEFT JOIN empleados e ON d.id_departamento = e.id_departamento
                    GROUP BY d.id_departamento, d.nombre_departamento
                    ORDER BY cantidad DESC
                """
                cursor.execute(query)
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error obteniendo empleados por departamento: {e}")
            return []
    
    @staticmethod
    def get_salary_distribution() -> List[Dict]:
        """Obtiene distribución de salarios por rangos"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        CASE 
                            WHEN salario < 3000 THEN 'Menos de $3,000'
                            WHEN salario >= 3000 AND salario < 6000 THEN '$3,000 - $6,000'
                            WHEN salario >= 6000 AND salario < 10000 THEN '$6,000 - $10,000'
                            WHEN salario >= 10000 AND salario < 15000 THEN '$10,000 - $15,000'
                            WHEN salario >= 15000 THEN 'Más de $15,000'
                            ELSE 'Sin información'
                        END as rango_salario,
                        COUNT(*) as cantidad,
                        ROUND(AVG(salario), 2) as salario_promedio
                    FROM empleados 
                    WHERE salario IS NOT NULL
                    GROUP BY 
                        CASE 
                            WHEN salario < 3000 THEN 'Menos de $3,000'
                            WHEN salario >= 3000 AND salario < 6000 THEN '$3,000 - $6,000'
                            WHEN salario >= 6000 AND salario < 10000 THEN '$6,000 - $10,000'
                            WHEN salario >= 10000 AND salario < 15000 THEN '$10,000 - $15,000'
                            WHEN salario >= 15000 THEN 'Más de $15,000'
                            ELSE 'Sin información'
                        END
                    ORDER BY MIN(salario)
                """
                cursor.execute(query)
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error obteniendo distribución de salarios: {e}")
            return []
    
    @staticmethod
    def get_recent_activity() -> List[Dict]:
        """Obtiene actividad reciente del sistema (historial de trabajos)"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        e.primer_nombre || ' ' || e.apellido as empleado,
                        'Cambió de ' || t1.titulo_trabajo || ' a ' || t2.titulo_trabajo as accion,
                        h.fecha_fin as fecha,
                        d1.nombre_departamento as departamento_anterior,
                        d2.nombre_departamento as departamento_actual
                    FROM historial_trabajos h
                    JOIN empleados e ON h.id_empleado = e.id_empleado
                    JOIN trabajos t1 ON h.id_trabajo = t1.id_trabajo
                    JOIN trabajos t2 ON e.id_trabajo = t2.id_trabajo
                    LEFT JOIN departamentos d1 ON h.id_departamento = d1.id_departamento
                    LEFT JOIN departamentos d2 ON e.id_departamento = d2.id_departamento
                    WHERE h.fecha_fin > CURRENT_DATE - INTERVAL '30 days'
                    ORDER BY h.fecha_fin DESC
                    LIMIT 10
                """
                cursor.execute(query)
                activities = cursor.fetchall()
                return [dict(activity) for activity in activities]
        except Exception as e:
            logger.error(f"Error obteniendo actividad reciente: {e}")
            return []
    
    @staticmethod
    def get_top_earners(limit: int = 10) -> List[Dict]:
        """Obtiene los empleados con mayor salario"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        e.primer_nombre || ' ' || e.apellido as empleado,
                        e.salario,
                        t.titulo_trabajo,
                        d.nombre_departamento
                    FROM empleados e
                    JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                    JOIN departamentos d ON e.id_departamento = d.id_departamento
                    WHERE e.salario IS NOT NULL
                    ORDER BY e.salario DESC
                    LIMIT %s
                """
                cursor.execute(query, (limit,))
                top_earners = cursor.fetchall()
                return [dict(earner) for earner in top_earners]
        except Exception as e:
            logger.error(f"Error obteniendo top empleados por salario: {e}")
            return []
    
    @staticmethod
    def get_comprehensive_stats() -> Dict:
        """Obtiene todas las estadísticas para el dashboard"""
        try:
            return {
                "general": DashboardService.get_general_stats(),
                "empleados_por_departamento": DashboardService.get_employees_by_department(),
                "distribucion_salarios": DashboardService.get_salary_distribution(),
                "actividad_reciente": DashboardService.get_recent_activity(),
                "top_empleados": DashboardService.get_top_earners(),
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas comprehensivas: {e}")
            return {}

# Instancia global del servicio
dashboard_service = DashboardService()
