# ===================================================
# SERVICIO DE DEPARTAMENTOS
# ===================================================

from typing import List, Dict, Optional
import logging

from app.core.database import DatabaseManager

logger = logging.getLogger(__name__)

class DepartmentService:
    """Servicio para manejo de departamentos"""
    
    @staticmethod
    def get_all() -> List[Dict]:
        """Obtiene todos los departamentos con información completa"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        d.id_departamento,
                        d.nombre_departamento,
                        COALESCE(g.primer_nombre || ' ' || g.apellido, 'Sin gerente') as gerente,
                        u.ciudad || ', ' || p.nombre_pais as ubicacion,
                        COUNT(e.id_empleado) as total_empleados,
                        COALESCE(AVG(e.salario), 0) as salario_promedio,
                        COALESCE(SUM(e.salario), 0) as nomina_departamento
                    FROM departamentos d
                    LEFT JOIN empleados g ON d.id_gerente = g.id_empleado
                    LEFT JOIN ubicaciones u ON d.id_ubicacion = u.id_ubicacion
                    LEFT JOIN paises p ON u.id_pais = p.id_pais
                    LEFT JOIN empleados e ON d.id_departamento = e.id_departamento
                    GROUP BY d.id_departamento, d.nombre_departamento, g.primer_nombre, g.apellido, u.ciudad, p.nombre_pais
                    ORDER BY d.nombre_departamento
                """
                cursor.execute(query)
                departments = cursor.fetchall()
                return [dict(dept) for dept in departments]
        except Exception as e:
            logger.error(f"Error obteniendo departamentos: {e}")
            return []
    
    @staticmethod
    def get_by_id(department_id: int) -> Optional[Dict]:
        """Obtiene un departamento por su ID"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        d.id_departamento,
                        d.nombre_departamento,
                        d.id_gerente,
                        COALESCE(g.primer_nombre || ' ' || g.apellido, 'Sin gerente') as gerente,
                        d.id_ubicacion,
                        u.ciudad,
                        u.estado_provincia,
                        p.nombre_pais,
                        COUNT(e.id_empleado) as total_empleados
                    FROM departamentos d
                    LEFT JOIN empleados g ON d.id_gerente = g.id_empleado
                    LEFT JOIN ubicaciones u ON d.id_ubicacion = u.id_ubicacion
                    LEFT JOIN paises p ON u.id_pais = p.id_pais
                    LEFT JOIN empleados e ON d.id_departamento = e.id_departamento
                    WHERE d.id_departamento = %s
                    GROUP BY d.id_departamento, d.nombre_departamento, d.id_gerente, g.primer_nombre, 
                             g.apellido, d.id_ubicacion, u.ciudad, u.estado_provincia, p.nombre_pais
                """
                cursor.execute(query, (department_id,))
                result = cursor.fetchone()
                return dict(result) if result else None
        except Exception as e:
            logger.error(f"Error obteniendo departamento {department_id}: {e}")
            return None
    
    @staticmethod
    def get_employees_by_department(department_id: int) -> List[Dict]:
        """Obtiene todos los empleados de un departamento específico"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        e.id_empleado,
                        e.primer_nombre,
                        e.apellido,
                        e.email,
                        e.salario,
                        t.titulo_trabajo,
                        COALESCE(g.primer_nombre || ' ' || g.apellido, 'Sin gerente') as gerente
                    FROM empleados e
                    JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                    LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
                    WHERE e.id_departamento = %s
                    ORDER BY e.apellido, e.primer_nombre
                """
                cursor.execute(query, (department_id,))
                employees = cursor.fetchall()
                return [dict(emp) for emp in employees]
        except Exception as e:
            logger.error(f"Error obteniendo empleados del departamento {department_id}: {e}")
            return []
    
    @staticmethod
    def get_department_stats() -> Dict:
        """Obtiene estadísticas de departamentos"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        d.nombre_departamento,
                        COUNT(e.id_empleado) as cantidad_empleados,
                        COALESCE(AVG(e.salario), 0) as salario_promedio,
                        COALESCE(SUM(e.salario), 0) as nomina_total,
                        COALESCE(MIN(e.salario), 0) as salario_minimo,
                        COALESCE(MAX(e.salario), 0) as salario_maximo
                    FROM departamentos d
                    LEFT JOIN empleados e ON d.id_departamento = e.id_departamento
                    GROUP BY d.id_departamento, d.nombre_departamento
                    ORDER BY cantidad_empleados DESC
                """
                cursor.execute(query)
                stats = cursor.fetchall()
                return [dict(stat) for stat in stats]
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas de departamentos: {e}")
            return []

# Instancia global del servicio
department_service = DepartmentService()
