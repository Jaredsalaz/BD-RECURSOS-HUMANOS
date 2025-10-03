# ===================================================
# CONEXIÓN Y MANEJO DE BASE DE DATOS CON ASYNCPG
# ===================================================

import asyncpg
import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import HTTPException, status

from app.core.config import settings

logger = logging.getLogger(__name__)

class AsyncDatabaseManager:
    """Manejador de conexiones asíncronas a la base de datos"""
    
    @staticmethod
    async def get_connection():
        """Obtiene una nueva conexión asíncrona a la base de datos"""
        try:
            conn = await asyncpg.connect(
                host=settings.DB_HOST,
                database=settings.DB_NAME,
                user=settings.DB_USER,
                password=settings.DB_PASSWORD,
                port=settings.DB_PORT
            )
            return conn
        except Exception as e:
            logger.error(f"Error conectando a la base de datos: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error de conexión a la base de datos"
            )
    
    @staticmethod
    async def test_connection() -> bool:
        """Prueba la conexión a la base de datos"""
        try:
            logger.info(f"Probando conexión asyncpg a: {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
            
            conn = await asyncpg.connect(
                host=settings.DB_HOST,
                database=settings.DB_NAME,
                user=settings.DB_USER,
                password=settings.DB_PASSWORD,
                port=settings.DB_PORT
            )
            
            result = await conn.fetchval("SELECT 1 as test")
            logger.info(f"Conexión asyncpg exitosa. Test result: {result}")
            
            await conn.close()
            return True
            
        except Exception as e:
            logger.error(f"Error en conexión asyncpg: {e}")
            return False

# Función helper para usar en el código síncrono
def test_connection_sync() -> bool:
    """Wrapper síncrono para test_connection"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(AsyncDatabaseManager.test_connection())
        loop.close()
        return result
    except Exception as e:
        logger.error(f"Error en test_connection_sync: {e}")
        return False
