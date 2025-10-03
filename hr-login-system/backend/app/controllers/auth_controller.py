# ===================================================
# CONTROLADOR DE AUTENTICACIÓN REAL
# ===================================================

from datetime import datetime, timedelta
from typing import Optional
import bcrypt
import jwt
import logging
from fastapi import HTTPException, status
from app.core.database import get_db_connection
from app.core.config import settings

logger = logging.getLogger(__name__)

class AuthController:
    """Controlador para operaciones de autenticación con base de datos real"""
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verificar contraseña con hash bcrypt"""
        try:
            return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception as e:
            logger.error(f"Error verificando contraseña: {e}")
            return False
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """Crear token JWT"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire, "type": "access_token"})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    def authenticate_user(self, email: str, password: str):
        """Autenticar usuario por email y contraseña"""
        conn = get_db_connection()
        if not conn:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error de conexión a la base de datos"
            )
        
        try:
            cursor = conn.cursor()
            
            # Buscar usuario por email con información del empleado
            query = """
                SELECT 
                    u.id_usuario,
                    u.nombre_usuario,
                    u.email,
                    u.password_hash,
                    u.rol,
                    u.activo,
                    u.intentos_fallidos,
                    u.bloqueado_hasta,
                    u.id_empleado,
                    e.primer_nombre || ' ' || e.apellido as nombre_completo,
                    t.titulo_trabajo as cargo,
                    d.nombre_departamento
                FROM usuarios u
                LEFT JOIN empleados e ON u.id_empleado = e.id_empleado
                LEFT JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                LEFT JOIN departamentos d ON e.id_departamento = d.id_departamento
                WHERE u.email = %s AND u.activo = true
            """
            
            cursor.execute(query, (email,))
            user_data = cursor.fetchone()
            
            if not user_data:
                logger.warning(f"Intento de login con email inexistente: {email}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Credenciales incorrectas"
                )
            
            # Extraer datos del usuario
            (user_id, username, user_email, password_hash, rol, activo, 
             intentos_fallidos, bloqueado_hasta, id_empleado, nombre_completo, 
             cargo, departamento) = user_data
            
            # Verificar si el usuario está bloqueado
            if bloqueado_hasta and bloqueado_hasta > datetime.now():
                raise HTTPException(
                    status_code=status.HTTP_423_LOCKED,
                    detail=f"Usuario bloqueado hasta {bloqueado_hasta.strftime('%Y-%m-%d %H:%M:%S')}"
                )
            
            # Verificar contraseña
            if not self.verify_password(password, password_hash):
                # Incrementar intentos fallidos
                intentos_fallidos += 1
                bloqueado_hasta = None
                
                # Bloquear usuario después de 5 intentos fallidos
                if intentos_fallidos >= 5:
                    bloqueado_hasta = datetime.now() + timedelta(minutes=30)
                
                cursor.execute(
                    "UPDATE usuarios SET intentos_fallidos = %s, bloqueado_hasta = %s WHERE id_usuario = %s",
                    (intentos_fallidos, bloqueado_hasta, user_id)
                )
                conn.commit()
                
                if bloqueado_hasta:
                    logger.warning(f"Usuario {email} bloqueado por intentos fallidos")
                    raise HTTPException(
                        status_code=status.HTTP_423_LOCKED,
                        detail="Demasiados intentos fallidos. Usuario bloqueado por 30 minutos."
                    )
                else:
                    logger.warning(f"Contraseña incorrecta para: {email}")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Credenciales incorrectas"
                    )
            
            # Login exitoso - resetear intentos fallidos y actualizar último acceso
            cursor.execute(
                """UPDATE usuarios 
                   SET intentos_fallidos = 0, 
                       bloqueado_hasta = NULL, 
                       ultimo_acceso = %s 
                   WHERE id_usuario = %s""",
                (datetime.now(), user_id)
            )
            conn.commit()
            
            logger.info(f"Login exitoso para usuario: {email}")
            
            # Preparar datos del usuario para el token
            user_info = {
                "user_id": user_id,
                "username": username,
                "email": user_email,
                "rol": rol,
                "id_empleado": id_empleado,
                "nombre_completo": nombre_completo,
                "cargo": cargo,
                "departamento": departamento
            }
            
            return user_info
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error en autenticación: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error interno del servidor"
            )
        finally:
            if conn:
                conn.close()
    
    def login(self, email: str, password: str):
        """Proceso completo de login"""
        # Autenticar usuario
        user = self.authenticate_user(email, password)
        
        # Crear token de acceso
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = self.create_access_token(
            data={"sub": user["email"], "user_id": user["user_id"], "rol": user["rol"]},
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": {
                "id": user["user_id"],
                "username": user["username"],
                "email": user["email"],
                "rol": user["rol"],
                "id_empleado": user["id_empleado"],
                "nombre_completo": user["nombre_completo"],
                "cargo": user["cargo"],
                "departamento": user["departamento"]
            }
        }
    
    def verify_token(self, token: str):
        """Verificar token JWT"""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            email: str = payload.get("sub")
            user_id: int = payload.get("user_id")
            rol: str = payload.get("rol")
            
            if email is None or user_id is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token inválido"
                )
            
            return {
                "email": email,
                "user_id": user_id,
                "rol": rol
            }
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expirado"
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido"
            )

# Instancia global del controlador
auth_controller = AuthController()
