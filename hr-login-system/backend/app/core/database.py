# ===================================================
# CONEXIÓN Y MANEJO DE BASE DE DATOS - SIMPLE
# ===================================================

import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import logging
from fastapi import HTTPException, status

from app.core.config import settings

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manejador de conexiones a la base de datos - Version Simple"""
    
    @staticmethod
    def get_connection():
        """Obtiene una nueva conexión a la base de datos - SIMPLE"""
        try:
            # Conexión súper simple
            conn = psycopg2.connect(settings.DATABASE_URL)
            return conn
        except Exception as e:
            logger.error(f"❌ Error conectando: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error de conexión a la base de datos"
            )
    
    @staticmethod
    @contextmanager
    def get_db_cursor(dictionary=True):
        """Context manager para manejo automático de conexiones"""
        conn = None
        try:
            conn = DatabaseManager.get_connection()
            cursor_factory = RealDictCursor if dictionary else None
            cursor = conn.cursor(cursor_factory=cursor_factory)
            yield cursor
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error en operación de base de datos: {e}")
            raise
        finally:
            if conn:
                conn.close()

    @staticmethod
    def test_connection():
        """Probar conexión a la base de datos"""
        try:
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            conn.close()
            return result is not None
        except Exception as e:
            logger.error(f"Error en test_connection: {e}")
            return False

# Función helper para compatibilidad
def get_db_connection():
    """Función helper para obtener conexión a la base de datos"""
    return DatabaseManager.get_connection()
    
    @staticmethod
    def test_connection() -> bool:
        """Prueba la conexión a la base de datos - SIMPLE"""
        try:
            logger.info(f"🔗 Conectando a: {settings.DATABASE_URL[:50]}...")
            
            # Test súper simple
            conn = psycopg2.connect(settings.DATABASE_URL)
            cursor = conn.cursor()
            cursor.execute("SELECT 1;")
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            logger.info(f"✅ Conexión exitosa! Test: {result[0]}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error de conexión: {e}")
            return False
