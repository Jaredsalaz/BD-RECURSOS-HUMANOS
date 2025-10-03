# ===================================================
# MODELOS PYDANTIC PARA VALIDACIÓN DE DATOS
# ===================================================

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date

# ===================================================
# MODELOS DE AUTENTICACIÓN
# ===================================================

class LoginRequest(BaseModel):
    """Modelo para solicitud de login"""
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    """Modelo para respuesta de login exitoso"""
    access_token: str
    token_type: str
    user_info: dict

class UserInfo(BaseModel):
    """Información básica del usuario autenticado"""
    id_empleado: int
    primer_nombre: str
    apellido: str
    email: str
    departamento: str
    titulo_trabajo: str

# ===================================================
# MODELOS DE EMPLEADOS - BÁSICOS
# ===================================================

class EmployeeBase(BaseModel):
    """Modelo base de empleado"""
    primer_nombre: str = Field(..., min_length=1, max_length=50)
    apellido: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    numero_telefono: Optional[str] = Field(None, max_length=20)
    fecha_contratacion: date
    salario: float = Field(..., gt=0)
    porcentaje_comision: Optional[float] = Field(None, ge=0, le=1)
    id_trabajo: str = Field(..., max_length=10)
    id_departamento: int = Field(..., gt=0)
    id_gerente: Optional[int] = Field(None, gt=0)

class EmployeeCreate(EmployeeBase):
    """Modelo para crear nuevo empleado"""
    pass

class EmployeeUpdate(BaseModel):
    """Modelo para actualizar empleado"""
    primer_nombre: Optional[str] = Field(None, min_length=1, max_length=50)
    apellido: Optional[str] = Field(None, min_length=1, max_length=50)
    email: Optional[EmailStr] = None
    numero_telefono: Optional[str] = Field(None, max_length=20)
    fecha_contratacion: Optional[date] = None
    salario: Optional[float] = Field(None, gt=0)
    porcentaje_comision: Optional[float] = Field(None, ge=0, le=1)
    id_trabajo: Optional[str] = Field(None, max_length=10)
    id_departamento: Optional[int] = Field(None, gt=0)
    id_gerente: Optional[int] = Field(None, gt=0)

class EmployeeResponse(BaseModel):
    """Modelo de respuesta de empleado con relaciones"""
    id_empleado: int
    primer_nombre: str
    apellido: str
    email: str
    numero_telefono: Optional[str]
    fecha_contratacion: str
    salario: float
    porcentaje_comision: Optional[float]
    id_trabajo: str
    id_departamento: int
    id_gerente: Optional[int]
    # Campos calculados/relacionados
    titulo_trabajo: str
    nombre_departamento: str
    nombre_gerente: Optional[str]
    # Información adicional
    trabajo_salario_minimo: Optional[float]
    trabajo_salario_maximo: Optional[float]
    ubicacion_ciudad: Optional[str]
    ubicacion_estado: Optional[str]
    ubicacion_direccion: Optional[str]
    pais: Optional[str]

class EmployeeDetailResponse(BaseModel):
    """Modelo de respuesta detallada de empleado"""
    # Información básica
    id_empleado: int
    primer_nombre: str
    apellido: str
    email: str
    numero_telefono: Optional[str]
    fecha_contratacion: str
    salario: float
    porcentaje_comision: Optional[float]
    
    # Información laboral
    id_trabajo: str
    titulo_trabajo: str
    salario_minimo_trabajo: Optional[float]
    salario_maximo_trabajo: Optional[float]
    
    # Información departamental
    id_departamento: int
    nombre_departamento: str
    
    # Información de ubicación
    ubicacion: Dict[str, Optional[str]]
    
    # Relaciones jerárquicas
    gerente: Optional[Dict[str, Any]]
    subordinados: List[Dict[str, Any]]
    
    # Historial laboral
    historial_trabajos: List[Dict[str, Any]]
    
    # Estadísticas calculadas
    anos_experiencia: int
    compensacion_total: float
    porcentaje_del_maximo_salarial: Optional[float]

class PaginatedEmployeeResponse(BaseModel):
    """Respuesta paginada de empleados"""
    items: List[EmployeeResponse]
    total: int
    page: int
    per_page: int
    total_pages: int

# ===================================================
# MODELOS DE DEPARTAMENTOS
# ===================================================

class Department(BaseModel):
    """Modelo de departamento"""
    id_departamento: int
    nombre_departamento: str
    gerente: Optional[str] = None
    ubicacion: str
    total_empleados: int

class DepartmentCreate(BaseModel):
    """Modelo para crear departamento"""
    nombre_departamento: str
    id_gerente: Optional[int] = None
    id_ubicacion: int

# ===================================================
# MODELOS DE TRABAJOS
# ===================================================

class Job(BaseModel):
    """Modelo de trabajo/puesto"""
    id_trabajo: str
    titulo_trabajo: str
    salario_minimo: Optional[float] = None
    salario_maximo: Optional[float] = None

class JobResponse(BaseModel):
    """Respuesta de trabajo con detalles"""
    id_trabajo: str
    titulo_trabajo: str
    salario_minimo: Optional[float]
    salario_maximo: Optional[float]

# ===================================================
# MODELOS DE DASHBOARD
# ===================================================

class DashboardStats(BaseModel):
    """Estadísticas del dashboard"""
    total_empleados: int
    total_departamentos: int
    nomina_total: float
    empleados_por_departamento: List[dict]
    actividad_reciente: Optional[List[dict]] = []

# ===================================================
# MODELOS DE RESPUESTA GENÉRICOS
# ===================================================

class ApiResponse(BaseModel):
    """Respuesta estándar de la API"""
    status: str
    message: str
    data: Optional[dict] = None
    timestamp: Optional[str] = None

class ErrorResponse(BaseModel):
    """Respuesta de error"""
    status: str = "error"
    message: str
    error_code: Optional[str] = None
    timestamp: Optional[str] = None

class PaginatedResponse(BaseModel):
    """Respuesta paginada genérica"""
    total: int
    limit: int
    offset: int
    data: List[dict]

class SuccessResponse(BaseModel):
    """Respuesta de éxito simple"""
    message: str
    data: Optional[Dict[str, Any]] = None
