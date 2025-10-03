"""
Rutas para gestión de empleados
Incluye todas las operaciones CRUD y consultas con relaciones completas
"""

from fastapi import APIRouter, Depends, Query, Path, HTTPException, status
from typing import Optional, Dict, Any, List
from app.controllers.employee_controller import employee_controller
from app.services.auth_service import auth_service

# Router para empleados
employee_router = APIRouter(
    prefix="/employees",
    tags=["Employees"],
    responses={404: {"description": "Not found"}}
)

@employee_router.get("/",
                    summary="Lista de empleados con relaciones",
                    description="Obtiene lista paginada de empleados con información completa de trabajo, departamento y gerente usando INNER JOIN")
async def get_employees_with_relations(
    skip: int = Query(default=0, ge=0, description="Número de registros a omitir"),
    limit: int = Query(default=50, ge=1, le=100, description="Límite de resultados"),
    search: Optional[str] = Query(default=None, description="Término de búsqueda (nombre, apellido, email, trabajo)"),
    department_id: Optional[int] = Query(default=None, description="Filtrar por ID de departamento"),
    sort_field: str = Query(default="apellido", description="Campo para ordenar (apellido, primer_nombre, salario, etc.)"),
    sort_direction: str = Query(default="asc", description="Dirección de ordenamiento (asc/desc)"),
    current_user_email: str = Depends(auth_service.verify_token)
):
    """Obtiene lista de empleados con información completa de relaciones"""
    return await employee_controller.get_employees_with_relations(
        skip=skip,
        limit=limit,
        search=search,
        department_id=department_id,
        sort_field=sort_field,
        sort_direction=sort_direction,
        current_user_email=current_user_email
    )

@employee_router.get("/{employee_id}",
                    summary="Detalle completo de empleado",
                    description="Obtiene información detallada de un empleado con todas sus relaciones, subordinados e historial")
async def get_employee_detail(
    employee_id: int = Path(..., description="ID del empleado", ge=1),
    current_user_email: str = Depends(auth_service.verify_token)
):
    """Obtiene detalles completos de un empleado específico"""
    return employee_controller.get_employee_detail(employee_id, current_user_email)

@employee_router.post("/",
                     summary="Crear nuevo empleado",
                     description="Crea un nuevo empleado en el sistema")
async def create_employee(
    employee_data: Dict[str, Any],
    current_user_email: str = Depends(auth_service.verify_token)
):
    """Crear un nuevo empleado"""
    # Validaciones básicas
    required_fields = ['primer_nombre', 'apellido', 'email', 'fecha_contratacion', 'id_trabajo', 'salario', 'id_departamento']
    missing_fields = [field for field in required_fields if field not in employee_data or not employee_data[field]]
    
    if missing_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Campos requeridos faltantes: {', '.join(missing_fields)}"
        )
    
    return await employee_controller.create_employee(employee_data, current_user_email)

@employee_router.put("/{employee_id}",
                    summary="Actualizar empleado",
                    description="Actualiza la información de un empleado existente")
async def update_employee(
    employee_id: int = Path(..., description="ID del empleado", ge=1),
    employee_data: Dict[str, Any] = ...,
    current_user_email: str = Depends(auth_service.verify_token)
):
    """Actualizar un empleado existente"""
    return employee_controller.update_employee(employee_id, employee_data, current_user_email)

@employee_router.delete("/{employee_id}",
                       summary="Eliminar empleado",
                       description="Elimina un empleado del sistema (verifica que no tenga subordinados)")
async def delete_employee(
    employee_id: int = Path(..., description="ID del empleado", ge=1),
    current_user_email: str = Depends(auth_service.verify_token)
):
    """Eliminar un empleado"""
    return await employee_controller.delete_employee(employee_id, current_user_email)

@employee_router.get("/data/departments",
                    summary="Lista de departamentos",
                    description="Obtiene lista de todos los departamentos disponibles")
async def get_departments():
    """Obtener lista de departamentos para formularios"""
    return await employee_controller.get_departments()

@employee_router.get("/data/jobs",
                    summary="Lista de trabajos",
                    description="Obtiene lista de todos los trabajos disponibles con rangos salariales")
async def get_jobs():
    """Obtener lista de trabajos para formularios"""
    return await employee_controller.get_jobs()
