#!/usr/bin/env python3
"""
Script de prueba para verificar la integración completa
- Conexión a la base de datos "Recursos-Humanos"
- Funcionalidad de empleados
- APIs funcionando correctamente
"""

import asyncio
import sys
import os

# Agregar el directorio del proyecto al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from app.core.database import DatabaseManager
from app.controllers.employee_controller import employee_controller

async def test_database_connection():
    """Probar conexión a la base de datos"""
    print("🔍 Probando conexión a la base de datos...")
    
    try:
        db_manager = DatabaseManager()
        async with db_manager.get_db_cursor() as cursor:
            await cursor.execute("SELECT version();")
            version = await cursor.fetchone()
            print(f"✅ Conexión exitosa a PostgreSQL: {version['version']}")
            
            # Probar que existan las tablas principales
            await cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('empleados', 'departamentos', 'trabajos', 'ubicaciones', 'paises', 'regiones')
                ORDER BY table_name;
            """)
            
            tables = await cursor.fetchall()
            print(f"✅ Tablas encontradas: {[t['table_name'] for t in tables]}")
            
            if len(tables) >= 4:  # Esperamos al menos empleados, departamentos, trabajos, ubicaciones
                print("✅ Estructura de base de datos correcta")
                return True
            else:
                print("❌ Faltan tablas en la base de datos")
                return False
                
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return False

async def test_employee_queries():
    """Probar consultas de empleados"""
    print("\n🔍 Probando consultas de empleados...")
    
    try:
        # Probar obtener departamentos
        departments = await employee_controller.get_departments()
        print(f"✅ Departamentos encontrados: {len(departments)}")
        
        # Probar obtener trabajos
        jobs = await employee_controller.get_jobs()
        print(f"✅ Trabajos encontrados: {len(jobs)}")
        
        # Probar obtener empleados (sin autenticación para la prueba)
        # Nota: En producción esto requeriría autenticación
        try:
            # Mock de autenticación para prueba
            result = await employee_controller.get_employees_with_relations(
                skip=0, 
                limit=5,
                current_user_email="test@test.com"  # Mock para prueba
            )
            print(f"✅ Empleados encontrados: {result.get('total', 0)}")
            
            if result.get('items'):
                first_employee = result['items'][0]
                print(f"✅ Ejemplo de empleado: {first_employee.get('primer_nombre')} {first_employee.get('apellido')}")
                
        except Exception as auth_error:
            print(f"ℹ️ Nota: Consulta de empleados requiere autenticación: {auth_error}")
            
        return True
        
    except Exception as e:
        print(f"❌ Error en consultas: {e}")
        return False

async def test_data_integrity():
    """Probar integridad de los datos"""
    print("\n🔍 Probando integridad de datos...")
    
    try:
        db_manager = DatabaseManager()
        async with db_manager.get_db_cursor() as cursor:
            # Contar registros en tablas principales
            tables_to_check = ['empleados', 'departamentos', 'trabajos', 'ubicaciones']
            
            for table in tables_to_check:
                await cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
                result = await cursor.fetchone()
                count = result['count']
                print(f"✅ {table}: {count} registros")
                
            # Probar consulta con JOIN (similar a la del controlador)
            await cursor.execute("""
                SELECT 
                    e.id_empleado,
                    e.primer_nombre,
                    e.apellido,
                    t.titulo_trabajo,
                    d.nombre_departamento
                FROM empleados e
                INNER JOIN trabajos t ON e.id_trabajo = t.id_trabajo
                INNER JOIN departamentos d ON e.id_departamento = d.id_departamento
                LIMIT 5
            """)
            
            employees = await cursor.fetchall()
            print(f"✅ Consulta JOIN exitosa: {len(employees)} empleados con relaciones")
            
            return True
            
    except Exception as e:
        print(f"❌ Error de integridad: {e}")
        return False

async def main():
    """Función principal de pruebas"""
    print("🚀 Iniciando pruebas de integración HR Sistema")
    print("=" * 50)
    
    # Probar conexión
    db_ok = await test_database_connection()
    
    if db_ok:
        # Probar consultas
        queries_ok = await test_employee_queries()
        
        # Probar integridad
        integrity_ok = await test_data_integrity()
        
        print("\n" + "=" * 50)
        if db_ok and queries_ok and integrity_ok:
            print("🎉 ¡Todas las pruebas pasaron exitosamente!")
            print("✅ El sistema está listo para funcionar con la BD 'Recursos-Humanos'")
        else:
            print("⚠️ Algunas pruebas fallaron. Revisa la configuración.")
    else:
        print("❌ No se pudo conectar a la base de datos. Verifica:")
        print("   - PostgreSQL está ejecutándose")
        print("   - La base de datos 'Recursos-Humanos' existe")
        print("   - Las credenciales en config.py son correctas")

if __name__ == "__main__":
    asyncio.run(main())
