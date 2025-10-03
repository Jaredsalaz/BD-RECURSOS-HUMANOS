# ===================================================
# RUTAS DE AUTENTICACIÓN - VERSIÓN SIMPLE
# ===================================================

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
import logging

logger = logging.getLogger(__name__)

# Router básico
router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# Modelos básicos
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

# Ruta de login básica
@router.post("/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    """Login básico - usando usuarios de la BD"""
    try:
        from app.controllers.auth_controller import auth_controller
        
        # Procesar login con BD real
        result = auth_controller.login(login_data.email, login_data.password)
        
        return LoginResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en login: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )

# Health check básico para auth
@router.get("/health")
async def auth_health():
    """Health check para autenticación"""
    return {"status": "ok", "module": "auth"}
