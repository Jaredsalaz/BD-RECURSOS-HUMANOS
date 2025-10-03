# ===================================================
# SERVICIO DE EMPLEADOS
# ===================================================

from typing import Optional, Dict, List
import logging
from datetime import datetime

from app.core.database import DatabaseManager

logger = logging.getLogger(__name__)

class EmployeeService:
    """Servicio para manejo de empleados"""
    
    @staticmethod
    def get_by_email(email: str) -> Optional[Dict]:
        """Obtiene un empleado por su email"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        e.id_empleado,
                        e.primer_nombre,
                        e.apellido,
                        e.email,
                        e.numero_telefono,
                        e.fecha_contratacion,
                        e.salario,
                        d.nombre_departamento,
                        t.titulo_trabajo,
                        COALESCE(g.primer_nombre || ' ' || g.apellido, 'Sin gerente') as gerente
                    FROM empleados e
                    JOIN departamentos d ON e.id_departamento = d.id_departamento
                    JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                    LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
                    WHERE e.email = %s
                """
                cursor.execute(query, (email,))
                result = cursor.fetchone()
                return dict(result) if result else None
        except Exception as e:
            logger.error(f"Error consultando empleado por email {email}: {e}")
            return None
    
    @staticmethod
    def get_by_id(employee_id: int) -> Optional[Dict]:
        """Obtiene un empleado por su ID"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT 
                        e.id_empleado,
                        e.primer_nombre,
                        e.apellido,
                        e.email,
                        e.numero_telefono,
                        e.fecha_contratacion,
                        e.salario,
                        e.porcentaje_comision,
                        e.id_departamento,
                        e.id_trabajo,
                        e.id_gerente,
                        d.nombre_departamento,
                        t.titulo_trabajo,
                        COALESCE(g.primer_nombre || ' ' || g.apellido, 'Sin gerente') as gerente,
                        u.ciudad || ', ' || p.nombre_pais as ubicacion_departamento
                    FROM empleados e
                    JOIN departamentos d ON e.id_departamento = d.id_departamento
                    JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                    LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
                    LEFT JOIN ubicaciones u ON d.id_ubicacion = u.id_ubicacion
                    LEFT JOIN paises p ON u.id_pais = p.id_pais
                    WHERE e.id_empleado = %s
                """
                cursor.execute(query, (employee_id,))
                result = cursor.fetchone()
                return dict(result) if result else None
        except Exception as e:
            logger.error(f"Error consultando empleado por ID {employee_id}: {e}")
            return None
    
    @staticmethod
    def get_all(limit: int = 50, offset: int = 0) -> Dict:
        """Obtiene todos los empleados con paginación"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                # Contar total
                cursor.execute("SELECT COUNT(*) as total FROM empleados")
                total = cursor.fetchone()['total']
                
                # Obtener empleados
                query = """
                    SELECT 
                        e.id_empleado,
                        e.primer_nombre,
                        e.apellido,
                        e.email,
                        e.numero_telefono,
                        e.fecha_contratacion,
                        e.salario,
                        e.porcentaje_comision,
                        d.nombre_departamento,
                        t.titulo_trabajo,
                        COALESCE(g.primer_nombre || ' ' || g.apellido, 'Sin gerente') as gerente
                    FROM empleados e
                    JOIN departamentos d ON e.id_departamento = d.id_departamento
                    JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                    LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
                    ORDER BY e.apellido, e.primer_nombre
                    LIMIT %s OFFSET %s
                """
                cursor.execute(query, (limit, offset))
                employees = cursor.fetchall()
                
                return {
                    "total": total,
                    "limit": limit,
                    "offset": offset,
                    "employees": [dict(emp) for emp in employees]
                }
        except Exception as e:
            logger.error(f"Error obteniendo empleados: {e}")
            return {"total": 0, "limit": limit, "offset": offset, "employees": []}
    
    @staticmethod
    def search_employees(query: str, limit: int = 20) -> List[Dict]:
        """Busca empleados por nombre, apellido o email"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                search_query = """
                    SELECT 
                        e.id_empleado,
                        e.primer_nombre,
                        e.apellido,
                        e.email,
                        d.nombre_departamento,
                        t.titulo_trabajo
                    FROM empleados e
                    JOIN departamentos d ON e.id_departamento = d.id_departamento
                    JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                    WHERE 
                        LOWER(e.primer_nombre) LIKE LOWER(%s) OR
                        LOWER(e.apellido) LIKE LOWER(%s) OR
                        LOWER(e.email) LIKE LOWER(%s) OR
                        LOWER(e.primer_nombre || ' ' || e.apellido) LIKE LOWER(%s)
                    ORDER BY e.apellido, e.primer_nombre
                    LIMIT %s
                """
                search_pattern = f"%{query}%"
                cursor.execute(search_query, (search_pattern, search_pattern, search_pattern, search_pattern, limit))
                results = cursor.fetchall()
                
                return [dict(emp) for emp in results]
        except Exception as e:
            logger.error(f"Error buscando empleados: {e}")
            return []

    @staticmethod
    async def get_employees_with_relations(
        skip: int = 0,
        limit: int = 50,
        search: Optional[str] = None,
        department_id: Optional[int] = None,
        sort_field: str = "apellido",
        sort_direction: str = "asc"
    ) -> Dict:
        """
        🔧 SERVICIO - Obtener empleados con relaciones (Aquí SÍ van los queries)
        """
        try:
            # ✅ Construir query complejo con JOINs
            base_query = """
                SELECT 
                    e.id_empleado,
                    e.primer_nombre,
                    e.apellido,
                    e.email,
                    e.numero_telefono,
                    e.fecha_contratacion,
                    e.salario,
                    e.porcentaje_comision,
                    e.id_trabajo,
                    e.id_departamento,
                    e.id_gerente,
                    -- Información del trabajo
                    t.titulo_trabajo,
                    t.salario_minimo as trabajo_salario_minimo,
                    t.salario_maximo as trabajo_salario_maximo,
                    -- Información del departamento
                    d.nombre_departamento,
                    -- Información del gerente
                    g.primer_nombre as gerente_nombre,
                    g.apellido as gerente_apellido,
                    -- Información de ubicación
                    u.ciudad,
                    u.estado_provincia,
                    u.direccion_calle,
                    p.nombre_pais
                FROM empleados e
                INNER JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                INNER JOIN departamentos d ON e.id_departamento = d.id_departamento
                LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
                LEFT JOIN ubicaciones u ON d.id_ubicacion = u.id_ubicacion
                LEFT JOIN paises p ON u.id_pais = p.id_pais
            """
            
            # ✅ Construir filtros
            where_conditions = []
            params = []
            
            if search:
                search_condition = """
                    (LOWER(e.primer_nombre) LIKE LOWER(%s) OR 
                     LOWER(e.apellido) LIKE LOWER(%s) OR 
                     LOWER(e.email) LIKE LOWER(%s) OR 
                     LOWER(t.titulo_trabajo) LIKE LOWER(%s))
                """
                search_param = f"%{search}%"
                where_conditions.append(search_condition)
                params.extend([search_param, search_param, search_param, search_param])
            
            if department_id:
                where_conditions.append("e.id_departamento = %s")
                params.append(department_id)
            
            # ✅ Agregar WHERE
            if where_conditions:
                base_query += " WHERE " + " AND ".join(where_conditions)
            
            # ✅ Agregar ORDER BY
            valid_sort_fields = {
                "id_empleado": "e.id_empleado",
                "primer_nombre": "e.primer_nombre", 
                "apellido": "e.apellido",
                "email": "e.email",
                "fecha_contratacion": "e.fecha_contratacion",
                "salario": "e.salario",
                "titulo_trabajo": "t.titulo_trabajo",
                "nombre_departamento": "d.nombre_departamento"
            }
            
            sort_column = valid_sort_fields.get(sort_field, "e.apellido")
            sort_dir = "ASC" if sort_direction.lower() == "asc" else "DESC"
            base_query += f" ORDER BY {sort_column} {sort_dir}"
            
            # ✅ Query para contar total
            count_query = """
                SELECT COUNT(*) as total
                FROM empleados e
                INNER JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                INNER JOIN departamentos d ON e.id_departamento = d.id_departamento
                LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
            """
            
            if where_conditions:
                count_query += " WHERE " + " AND ".join(where_conditions)
            
            # ✅ Agregar paginación
            base_query += " LIMIT %s OFFSET %s"
            params.extend([limit, skip])
            
            with DatabaseManager.get_db_cursor() as cursor:
                # Obtener total
                cursor.execute(count_query, params[:-2] if params else [])
                total_result = cursor.fetchone()
                total = total_result['total'] if total_result else 0
                
                # Obtener empleados
                cursor.execute(base_query, params)
                employees_data = cursor.fetchall()
                
                # ✅ Formatear datos
                employees = []
                for emp_data in employees_data:
                    manager_name = None
                    if emp_data['gerente_nombre'] and emp_data['gerente_apellido']:
                        manager_name = f"{emp_data['gerente_nombre']} {emp_data['gerente_apellido']}"
                    
                    employee = {
                        "id_empleado": emp_data['id_empleado'],
                        "primer_nombre": emp_data['primer_nombre'],
                        "apellido": emp_data['apellido'],
                        "email": emp_data['email'],
                        "numero_telefono": emp_data['numero_telefono'],
                        "fecha_contratacion": emp_data['fecha_contratacion'].isoformat() if emp_data['fecha_contratacion'] else None,
                        "salario": float(emp_data['salario']) if emp_data['salario'] else 0.0,
                        "porcentaje_comision": float(emp_data['porcentaje_comision']) if emp_data['porcentaje_comision'] else None,
                        "id_trabajo": emp_data['id_trabajo'],
                        "id_departamento": emp_data['id_departamento'],
                        "id_gerente": emp_data['id_gerente'],
                        "titulo_trabajo": emp_data['titulo_trabajo'],
                        "nombre_departamento": emp_data['nombre_departamento'],
                        "nombre_gerente": manager_name,
                        "trabajo_salario_minimo": float(emp_data['trabajo_salario_minimo']) if emp_data['trabajo_salario_minimo'] else None,
                        "trabajo_salario_maximo": float(emp_data['trabajo_salario_maximo']) if emp_data['trabajo_salario_maximo'] else None,
                        "ubicacion_ciudad": emp_data['ciudad'],
                        "ubicacion_estado": emp_data['estado_provincia'],
                        "ubicacion_direccion": emp_data['direccion_calle'],
                        "pais": emp_data['nombre_pais']
                    }
                    employees.append(employee)
                
                return {
                    "items": employees,
                    "total": total,
                    "page": skip // limit + 1,
                    "per_page": limit,
                    "total_pages": (total + limit - 1) // limit
                }
                
        except Exception as e:
            logger.error(f"Error en servicio obteniendo empleados: {e}")
            raise

    @staticmethod
    async def create_employee(employee_data: Dict) -> Dict:
        """
        🔧 SERVICIO - Crear empleado (Lógica de negocio y BD)
        """
        try:
            logger.info(f"🔧 Creando empleado con datos: {employee_data}")
            with DatabaseManager.get_db_cursor() as cursor:
                # ✅ Validar email único
                cursor.execute("SELECT id_empleado FROM empleados WHERE email = %s", (employee_data['email'],))
                if cursor.fetchone():
                    raise ValueError(f"El email {employee_data['email']} ya está en uso")
                
                # ✅ Validar departamento existe
                cursor.execute("SELECT 1 FROM departamentos WHERE id_departamento = %s", (employee_data['id_departamento'],))
                if not cursor.fetchone():
                    raise ValueError("El departamento especificado no existe")
                
                # ✅ Validar trabajo existe
                cursor.execute("SELECT 1 FROM trabajos WHERE id_trabajo = %s", (employee_data['id_trabajo'],))
                if not cursor.fetchone():
                    raise ValueError("El trabajo especificado no existe")
                
                # ✅ Obtener siguiente ID
                cursor.execute("SELECT COALESCE(MAX(id_empleado), 0) + 1 as next_id FROM empleados")
                new_id = cursor.fetchone()['next_id']
                
                # ✅ Insertar empleado
                insert_query = """
                    INSERT INTO empleados (
                        id_empleado, primer_nombre, apellido, email, numero_telefono,
                        fecha_contratacion, id_trabajo, salario, porcentaje_comision,
                        id_departamento, id_gerente
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                
                cursor.execute(insert_query, [
                    new_id,
                    employee_data['primer_nombre'],
                    employee_data['apellido'],
                    employee_data['email'],
                    employee_data.get('numero_telefono'),
                    employee_data['fecha_contratacion'],
                    employee_data['id_trabajo'],
                    employee_data['salario'],
                    employee_data.get('porcentaje_comision'),
                    employee_data['id_departamento'],
                    employee_data.get('id_gerente')
                ])
                
                # ✅ Construir respuesta del empleado creado
                created_employee = {
                    'id_empleado': new_id,
                    'primer_nombre': employee_data['primer_nombre'],
                    'apellido': employee_data['apellido'],
                    'email': employee_data['email'],
                    'numero_telefono': employee_data.get('numero_telefono'),
                    'fecha_contratacion': employee_data['fecha_contratacion'],
                    'id_trabajo': employee_data['id_trabajo'],
                    'salario': employee_data['salario'],
                    'porcentaje_comision': employee_data.get('porcentaje_comision'),
                    'id_departamento': employee_data['id_departamento'],
                    'id_gerente': employee_data.get('id_gerente')
                }
                
                logger.info(f"✅ Empleado creado exitosamente: {created_employee}")
                return created_employee
                
        except Exception as e:
            logger.error(f"Error en servicio creando empleado: {e}")
            raise

    @staticmethod
    async def get_departments() -> List[Dict]:
        """🔧 SERVICIO - Obtener departamentos"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = "SELECT id_departamento, nombre_departamento FROM departamentos ORDER BY nombre_departamento"
                cursor.execute(query)
                departments = cursor.fetchall()
                
                return [dict(dept) for dept in departments]
                
        except Exception as e:
            logger.error(f"Error en servicio obteniendo departamentos: {e}")
            raise

    @staticmethod
    async def get_jobs() -> List[Dict]:
        """🔧 SERVICIO - Obtener trabajos"""
        try:
            with DatabaseManager.get_db_cursor() as cursor:
                query = """
                    SELECT id_trabajo, titulo_trabajo, salario_minimo, salario_maximo 
                    FROM trabajos 
                    ORDER BY titulo_trabajo
                """
                cursor.execute(query)
                jobs = cursor.fetchall()
                
                return [dict(job) for job in jobs]
                
        except Exception as e:
            logger.error(f"Error en servicio obteniendo trabajos: {e}")
            raise

# Instancia global del servicio
employee_service = EmployeeService()
