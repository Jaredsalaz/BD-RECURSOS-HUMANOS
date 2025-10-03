# ===================================================
# CONEXIÓN Y MANEJO DE BASE DE DATOS CON SQLALCHEMY 2.0
# ===================================================

import logging
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from app.core.config import settings

logger = logging.getLogger(__name__)

class ModernDatabaseManager:
    """Manejador de conexiones moderno usando SQLAlchemy 2.0"""
    
    _engine: Engine = None
    
    @classmethod
    def get_engine(cls) -> Engine:
        """Obtiene el engine de SQLAlchemy"""
        if cls._engine is None:
            try:
                # Construir URL de conexión con manejo de encoding
                database_url = f"postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
                
                # Configurar engine con opciones para manejo de encoding
                cls._engine = create_engine(
                    database_url,
                    echo=False,  # Cambiar a True para debug SQL
                    pool_pre_ping=True,
                    pool_recycle=300,
                    connect_args={
                        "client_encoding": "utf8",
                        "options": "-c timezone=UTC"
                    }
                )
                
                logger.info(f"Engine SQLAlchemy creado para: {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
                
            except Exception as e:
                logger.error(f"Error creando engine SQLAlchemy: {e}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Error configurando conexión a la base de datos"
                )
        
        return cls._engine
    
    @classmethod
    def test_connection(cls) -> bool:
        """Prueba la conexión a la base de datos"""
        try:
            engine = cls.get_engine()
            
            # Intentar conexión simple
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1 as test"))
                test_value = result.scalar()
                
                logger.info(f"✅ Conexión SQLAlchemy exitosa. Test result: {test_value}")
                
                # Verificar información de la base de datos
                db_info = conn.execute(text("SELECT version()"))
                version = db_info.scalar()
                logger.info(f"PostgreSQL version: {version[:50]}...")  # Truncar para evitar logs largos
                
                return True
                
        except SQLAlchemyError as e:
            logger.error(f"Error SQLAlchemy en conexión: {e}")
            return False
        except Exception as e:
            logger.error(f"Error general en test_connection: {e}")
            return False
    
    @classmethod
    def execute_query(cls, query: str, params: dict = None):
        """Ejecuta una consulta y devuelve los resultados"""
        try:
            engine = cls.get_engine()
            
            with engine.connect() as conn:
                if params:
                    result = conn.execute(text(query), params)
                else:
                    result = conn.execute(text(query))
                
                # Si es una consulta SELECT, devolver los resultados
                if query.strip().upper().startswith('SELECT'):
                    return result.fetchall()
                else:
                    conn.commit()
                    return result.rowcount
                    
        except SQLAlchemyError as e:
            logger.error(f"Error ejecutando consulta: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error ejecutando consulta en la base de datos"
            )
    
    @classmethod
    def close_engine(cls):
        """Cierra el engine de SQLAlchemy"""
        if cls._engine:
            cls._engine.dispose()
            cls._engine = None
            logger.info("Engine SQLAlchemy cerrado")
