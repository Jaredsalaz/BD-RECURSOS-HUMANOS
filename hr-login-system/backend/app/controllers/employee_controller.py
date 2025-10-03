"""
Controlador para gestión de empleados
Maneja todas las operaciones CRUD para empleados con relaciones completas
"""

from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status, Depends, Query
from app.models.schemas import (
    EmployeeResponse, EmployeeCreate, EmployeeUpdate,
    PaginatedEmployeeResponse, EmployeeDetailResponse
)
from app.services.auth_service import auth_service
from app.services.employee_service import employee_service
from app.core.database import DatabaseManager
import logging

logger = logging.getLogger(__name__)

class EmployeeController:
    def __init__(self):
        self.employee_service = employee_service

    async def get_employees_with_relations(
        self, 
        skip: int = Query(default=0, ge=0),
        limit: int = Query(default=50, ge=1, le=100),
        search: Optional[str] = Query(default=None),
        department_id: Optional[int] = Query(default=None),
        sort_field: str = Query(default="apellido"),
        sort_direction: str = Query(default="asc"),
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> Dict[str, Any]:
        """
        🎮 CONTROLLER - Obtener empleados con relaciones (Solo orquesta el flujo)
        """
        try:
            # ✅ Validar parámetros de entrada
            if limit > 100:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El límite máximo permitido es 100"
                )
            
            # ✅ Llamar al servicio (NO hacer queries aquí)
            result = await self.employee_service.get_employees_with_relations(
                skip=skip,
                limit=limit,
                search=search,
                department_id=department_id,
                sort_field=sort_field,
                sort_direction=sort_direction
            )
            
            # ✅ Log de auditoría
            logger.info(f"Usuario {current_user_email} consultó empleados: {result['total']} encontrados")
            
            # ✅ Formatear respuesta
            return {
                "status": "success",
                "message": f"Se encontraron {result['total']} empleados",
                "data": result
            }
            
        except HTTPException:
            raise
        except ValueError as e:
            logger.error(f"Error de validación en controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error inesperado en controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error interno del servidor"
            )

    def get_employee_detail(
        self, 
        employee_id: int,
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> Dict[str, Any]:
        """
        Obtener detalles completos de un empleado específico con todas las relaciones
        """
        try:
            # Consulta principal del empleado
            employee_query = """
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
                    t.salario_minimo,
                    t.salario_maximo,
                    -- Información del departamento
                    d.nombre_departamento,
                    -- Información del gerente
                    g.primer_nombre as gerente_nombre,
                    g.apellido as gerente_apellido,
                    g.email as gerente_email,
                    gt.titulo_trabajo as gerente_trabajo,
                    -- Información de ubicación
                    u.ciudad,
                    u.estado_provincia,
                    u.direccion_calle,
                    u.codigo_postal,
                    p.nombre_pais,
                    r.nombre_region
                FROM empleados e
                INNER JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                INNER JOIN departamentos d ON e.id_departamento = d.id_departamento
                LEFT JOIN empleados g ON e.id_gerente = g.id_empleado
                LEFT JOIN trabajos gt ON g.id_trabajo = gt.id_trabajo
                LEFT JOIN ubicaciones u ON d.id_ubicacion = u.id_ubicacion
                LEFT JOIN paises p ON u.id_pais = p.id_pais
                LEFT JOIN regiones r ON p.id_region = r.id_region
                WHERE e.id_empleado = %s
            """
            
            # Consulta para subordinados
            subordinates_query = """
                SELECT 
                    e.id_empleado,
                    e.primer_nombre,
                    e.apellido,
                    e.email,
                    t.titulo_trabajo,
                    d.nombre_departamento,
                    e.salario
                FROM empleados e
                INNER JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                INNER JOIN departamentos d ON e.id_departamento = d.id_departamento
                WHERE e.id_gerente = %s
                ORDER BY e.apellido, e.primer_nombre
            """
            
            # Consulta para historial laboral
            job_history_query = """
                SELECT 
                    h.fecha_inicio,
                    h.fecha_fin,
                    t.titulo_trabajo,
                    d.nombre_departamento
                FROM historial_trabajos h
                INNER JOIN trabajos t ON h.id_trabajo = t.id_trabajo
                INNER JOIN departamentos d ON h.id_departamento = d.id_departamento
                WHERE h.id_empleado = %s
                ORDER BY h.fecha_inicio DESC
            """
            
            with DatabaseManager.get_db_cursor() as cursor:
                # Obtener datos del empleado
                cursor.execute(employee_query, [employee_id])
                employee_data = cursor.fetchone()
                
                if not employee_data:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Empleado con ID {employee_id} no encontrado"
                    )
                
                # Obtener subordinados
                cursor.execute(subordinates_query, [employee_id])
                subordinates_data = cursor.fetchall()
                
                # Obtener historial laboral
                cursor.execute(job_history_query, [employee_id])
                job_history_data = cursor.fetchall()
                
                # Calcular estadísticas
                years_working = self._calculate_years_working(employee_data['fecha_contratacion'])
                total_compensation = self._calculate_total_compensation(
                    employee_data['salario'], 
                    employee_data['porcentaje_comision']
                )
                
                # Construir respuesta
                logger.info(f"📊 Datos del empleado {employee_id}: id_gerente={employee_data['id_gerente']}")
                
                manager_info = None
                if employee_data['gerente_nombre']:
                    manager_info = {
                        "id_empleado": employee_data['id_gerente'],
                        "nombre_completo": f"{employee_data['gerente_nombre']} {employee_data['gerente_apellido']}",
                        "email": employee_data['gerente_email'],
                        "puesto": employee_data['gerente_trabajo']
                    }
                    logger.info(f"👤 Gerente encontrado: {manager_info['nombre_completo']} (ID: {employee_data['id_gerente']})")
                else:
                    logger.info(f"👤 No hay gerente asignado para empleado {employee_id}")
                
                subordinates = [
                    {
                        "id_empleado": sub['id_empleado'],
                        "nombre_completo": f"{sub['primer_nombre']} {sub['apellido']}",
                        "email": sub['email'],
                        "titulo_trabajo": sub['titulo_trabajo'],
                        "departamento": sub['nombre_departamento'],
                        "salario": float(sub['salario']) if sub['salario'] else 0.0
                    }
                    for sub in subordinates_data
                ]
                
                job_history = [
                    {
                        "fecha_inicio": hist['fecha_inicio'].isoformat() if hist['fecha_inicio'] else None,
                        "fecha_fin": hist['fecha_fin'].isoformat() if hist['fecha_fin'] else None,
                        "titulo_trabajo": hist['titulo_trabajo'],
                        "departamento": hist['nombre_departamento']
                    }
                    for hist in job_history_data
                ]
                
                return {
                    # Información básica
                    "id_empleado": employee_data['id_empleado'],
                    "primer_nombre": employee_data['primer_nombre'],
                    "apellido": employee_data['apellido'],
                    "email": employee_data['email'],
                    "numero_telefono": employee_data['numero_telefono'],
                    "fecha_contratacion": employee_data['fecha_contratacion'].isoformat() if employee_data['fecha_contratacion'] else None,
                    "salario": float(employee_data['salario']) if employee_data['salario'] else 0.0,
                    "porcentaje_comision": float(employee_data['porcentaje_comision']) if employee_data['porcentaje_comision'] else None,
                    
                    # Información laboral
                    "id_trabajo": employee_data['id_trabajo'],
                    "titulo_trabajo": employee_data['titulo_trabajo'],
                    "salario_minimo_trabajo": float(employee_data['salario_minimo']) if employee_data['salario_minimo'] else None,
                    "salario_maximo_trabajo": float(employee_data['salario_maximo']) if employee_data['salario_maximo'] else None,
                    
                    # Información departamental
                    "id_departamento": employee_data['id_departamento'],
                    "nombre_departamento": employee_data['nombre_departamento'],
                    
                    # Información de jerarquía
                    "id_gerente": employee_data['id_gerente'],
                    
                    # Información de ubicación
                    "ubicacion": {
                        "ciudad": employee_data['ciudad'],
                        "estado_provincia": employee_data['estado_provincia'],
                        "direccion": employee_data['direccion_calle'],
                        "codigo_postal": employee_data['codigo_postal'],
                        "pais": employee_data['nombre_pais'],
                        "region": employee_data['nombre_region']
                    },
                    
                    # Relaciones jerárquicas
                    "gerente": manager_info,
                    "subordinados": subordinates,
                    
                    # Historial laboral
                    "historial_trabajos": job_history,
                    
                    # Estadísticas calculadas
                    "anos_experiencia": years_working,
                    "compensacion_total": total_compensation,
                    "porcentaje_del_maximo_salarial": self._calculate_salary_percentage(
                        employee_data['salario'], 
                        employee_data['salario_maximo']
                    )
                }
                
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error obteniendo detalles del empleado {employee_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error interno del servidor: {str(e)}"
            )

    async def create_employee(
        self, 
        employee_data: dict,
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> Dict[str, Any]:
        """
        🎮 CONTROLLER - Crear nuevo empleado (Solo orquesta el flujo)
        """
        try:
            # ✅ Validaciones de negocio básicas
            if not employee_data.get('email'):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email es requerido"
                )
            
            if not employee_data.get('primer_nombre'):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Primer nombre es requerido"
                )
            
            if not employee_data.get('apellido'):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Apellido es requerido"
                )
            
            # ✅ Llamar al servicio para crear empleado
            new_employee = await self.employee_service.create_employee(employee_data)
            
            # ✅ Validar que se creó correctamente
            if not new_employee:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Error creando empleado - no se pudo obtener el registro creado"
                )
            
            # ✅ Log de auditoría
            logger.info(f"Empleado creado exitosamente por {current_user_email}: ID {new_employee.get('id_empleado', 'N/A')}")
            
            # ✅ Formatear respuesta
            return {
                "status": "success",
                "message": "Empleado creado exitosamente",
                "data": new_employee
            }
                
        except HTTPException:
            raise
        except ValueError as e:
            logger.error(f"Error de validación creando empleado: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error inesperado creando empleado: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error interno del servidor"
            )

    def update_employee(
        self, 
        employee_id: int, 
        employee_data: dict,
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> Dict[str, Any]:
        """
        Actualizar un empleado existente
        """
        try:
            # Verificar que el empleado existe
            check_query = "SELECT id_empleado FROM empleados WHERE id_empleado = %s"
            
            # Construir query de actualización dinámicamente
            update_fields = []
            params = []
            
            field_mappings = {
                'primer_nombre': 'primer_nombre',
                'apellido': 'apellido',
                'email': 'email',
                'numero_telefono': 'numero_telefono',
                'fecha_contratacion': 'fecha_contratacion',
                'id_trabajo': 'id_trabajo',
                'salario': 'salario',
                'porcentaje_comision': 'porcentaje_comision',
                'id_departamento': 'id_departamento',
                'id_gerente': 'id_gerente'
            }
            
            for field_name, db_column in field_mappings.items():
                if field_name in employee_data and employee_data[field_name] is not None:
                    if field_name == 'id_gerente' and employee_data[field_name] == '':
                        update_fields.append(f"{db_column} = NULL")
                    else:
                        update_fields.append(f"{db_column} = %s")
                        params.append(employee_data[field_name])
            
            if not update_fields:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No se proporcionaron campos para actualizar"
                )
            
            update_query = f"""
                UPDATE empleados 
                SET {', '.join(update_fields)}
                WHERE id_empleado = %s
            """
            params.append(employee_id)
            
            with DatabaseManager.get_db_cursor() as cursor:
                # Verificar que el empleado existe
                cursor.execute(check_query, [employee_id])
                if not cursor.fetchone():
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Empleado con ID {employee_id} no encontrado"
                    )
                
                # Verificar email único si se está actualizando
                if 'email' in employee_data:
                    email_check_query = "SELECT id_empleado FROM empleados WHERE email = %s AND id_empleado != %s"
                    cursor.execute(email_check_query, [employee_data['email'], employee_id])
                    if cursor.fetchone():
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"El email {employee_data['email']} ya está en uso por otro empleado"
                        )
                
                # Actualizar empleado
                    cursor.execute(update_query, params)
                    cursor.connection.commit()
                
                # Retornar el empleado actualizado
                return self.get_employee_detail(employee_id, current_user_email)
                
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error actualizando empleado {employee_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error interno del servidor: {str(e)}"
            )

    async def delete_employee(
        self, 
        employee_id: int,
        current_user_email: str = Depends(auth_service.verify_token)
    ) -> Dict[str, str]:
        """
        Eliminar un empleado
        """
        try:
            # Verificar que el empleado existe
            check_query = "SELECT primer_nombre, apellido FROM empleados WHERE id_empleado = %s"
            
            # Verificar si tiene subordinados
            subordinates_query = "SELECT COUNT(*) as count FROM empleados WHERE id_gerente = %s"
            
            # Query de eliminación
            delete_query = "DELETE FROM empleados WHERE id_empleado = %s"
            
            with DatabaseManager.get_db_cursor() as cursor:
                # Verificar que el empleado existe
                cursor.execute(check_query, [employee_id])
                employee = cursor.fetchone()
                
                if not employee:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Empleado con ID {employee_id} no encontrado"
                    )
                
                # Verificar subordinados
                cursor.execute(subordinates_query, [employee_id])
                subordinates_result = cursor.fetchone()
                
                if subordinates_result['count'] > 0:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"No se puede eliminar el empleado porque tiene {subordinates_result['count']} subordinado(s). Reasigne o elimine primero a los subordinados."
                    )
                
                # Eliminar empleado
                cursor.execute(delete_query, [employee_id])
                
                return {
                    "message": f"Empleado {employee['primer_nombre']} {employee['apellido']} eliminado exitosamente"
                }
                
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error eliminando empleado {employee_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error interno del servidor: {str(e)}"
            )

    async def get_departments(self) -> List[Dict[str, Any]]:
        """🎮 CONTROLLER - Obtener departamentos (Solo orquesta el flujo)"""
        try:
            # ✅ Llamar al servicio
            departments = await self.employee_service.get_departments()
            
            return departments
                
        except Exception as e:
            logger.error(f"Error en controller obteniendo departamentos: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error interno del servidor"
            )

    async def get_jobs(self) -> List[Dict[str, Any]]:
        """🎮 CONTROLLER - Obtener trabajos (Solo orquesta el flujo)"""
        try:
            # ✅ Llamar al servicio
            jobs = await self.employee_service.get_jobs()
            
            return jobs
                
        except Exception as e:
            logger.error(f"Error en controller obteniendo trabajos: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error interno del servidor"
            )

    # Métodos auxiliares
    def _calculate_years_working(self, hire_date) -> int:
        """Calcular años trabajando"""
        from datetime import datetime
        if not hire_date:
            return 0
        
        if isinstance(hire_date, str):
            hire_date = datetime.strptime(hire_date, '%Y-%m-%d').date()
        
        today = datetime.now().date()
        return (today - hire_date).days // 365

    def _calculate_total_compensation(self, salary, commission_pct) -> float:
        """Calcular compensación total"""
        if not salary:
            return 0.0
        
        total = float(salary)
        if commission_pct:
            total += float(salary) * float(commission_pct)
        
        return total

    def _calculate_salary_percentage(self, current_salary, max_salary) -> Optional[float]:
        """Calcular porcentaje del salario máximo"""
        if not current_salary or not max_salary:
            return None
        
        return round((float(current_salary) / float(max_salary)) * 100, 1)

# Instancia del controlador
employee_controller = EmployeeController()
