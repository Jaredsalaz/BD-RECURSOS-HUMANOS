# ============================###### Paso 1: Navegar al directorio del proyecto
```bash
cd "c:\Users\MSI\Documents\SEMESTRE 8\BD ORACLE\BD-RECURSOS-HUMANOS\hr-login-system"
```

### Paso 2: Crear y activar entorno virtual (RECOMENDADO)
```bash
# Windows PowerShell
# Crear entorno virtual (solo la primera vez)
python -m venv .venv

# Activar entorno virtual
.\.venv\Scripts\Activate.ps1

# Si hay problemas con permisos en PowerShell:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
``` entorno virtual (RECOMENDADO)
```bash
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Si hay problemas con permisos en PowerShell:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```==============
# INSTRUCCIONES DE INSTALACIÓN Y EJECUCIÓN
# Sistema de Login HR - Backend Python FastAPI
# ===================================================

## 📋 REQUISITOS PREVIOS

1. **Python 3.8+** instalado en el sistema
2. **PostgreSQL** instalado y corriendo
3. **Git** (opcional, para clonar repositorio)

## 🗃️ CONFIGURACIÓN DE BASE DE DATOS

1. Asegúrate de que PostgreSQL esté corriendo
2. Crea la base de datos ejecutando el script principal:

```sql
-- Ejecutar en PostgreSQL
CREATE DATABASE recursos_humanos;
```

3. Ejecuta el script `script_recursos_humanos.sql` en la base de datos creada

## 🔧 INSTALACIÓN DEL BACKEND

### Paso 1: Navegar al directorio del backend
```bash
cd "c:\Users\MSI\Documents\SEMESTRE 8\BD ORACLE\BD-RECURSOS-HUMANOS\hr-login-system\backend"
```

### Paso 2: Crear entorno virtual (RECOMENDADO)
```bash
# Windows PowerShell
python -m venv venv
.\.venv\Scripts\Activate.ps1

# Si hay problemas con permisos en PowerShell:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Paso 3: Navegar al backend e instalar dependencias
```bash
cd backend
pip install -r requirements.txt
```

### Paso 4: Configurar variables de entorno
Edita el archivo `.env` con tus credenciales de PostgreSQL:

```env
DB_HOST=localhost
DB_NAME=recursos_humanos
DB_USER=tu_usuario_postgres
DB_PASSWORD=tu_password_postgres
DB_PORT=5432
```

## 🚀 EJECUTAR EL SERVIDOR

### Opción 1: Usando uvicorn directamente
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Opción 2: Usando Python
```bash
python main.py
```

El servidor estará disponible en: **http://localhost:8000**

## 📖 DOCUMENTACIÓN DE LA API

Una vez que el servidor esté corriendo, puedes acceder a:

- **Documentación Swagger UI**: http://localhost:8000/docs
- **Documentación ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🔐 AUTENTICACIÓN

### Endpoint de Login
```
POST /auth/login
Content-Type: application/json

{
    "email": "empleado@empresa.com",
    "password": "123456"
}
```

**Respuesta exitosa:**
```json
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer",
    "user_info": {
        "id_empleado": 1,
        "primer_nombre": "John",
        "apellido": "Doe",
        "email": "john.doe@empresa.com",
        "departamento": "IT",
        "titulo_trabajo": "Desarrollador"
    }
}
```

### Usar el Token
Incluye el token en el header de autorización:
```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

## 📊 ENDPOINTS DISPONIBLES

| Método | Endpoint | Descripción | Autenticación |
|--------|----------|-------------|---------------|
| GET | `/` | Información de la API | No |
| GET | `/health` | Estado del servidor | No |
| POST | `/auth/login` | Autenticación | No |
| GET | `/auth/me` | Usuario actual | Sí |
| GET | `/dashboard/stats` | Estadísticas | Sí |
| GET | `/employees` | Lista de empleados | Sí |

## 🧪 PROBAR LA API

### Usando cURL
```bash
# Login
curl -X POST "http://localhost:8000/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"email": "empleado@empresa.com", "password": "123456"}'

# Obtener estadísticas (reemplaza TOKEN)
curl -X GET "http://localhost:8000/dashboard/stats" \
     -H "Authorization: Bearer TOKEN"
```

### Usando la interfaz web
El frontend React se conectará automáticamente a este backend cuando ambos estén corriendo.

## 🛠️ DESARROLLO

### Estructura del proyecto
```
backend/
├── main.py              # Aplicación principal FastAPI
├── requirements.txt     # Dependencias Python
├── .env                # Variables de entorno
└── README.md           # Este archivo
```

### Variables de entorno importantes
- `SECRET_KEY`: Clave secreta para JWT (cambiar en producción)
- `DB_*`: Configuración de PostgreSQL
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Duración del token (30 min por defecto)

### Logs
La aplicación registra logs importantes:
- Conexiones a la base de datos
- Intentos de login (exitosos y fallidos)
- Errores del sistema

## ⚠️ NOTAS DE SEGURIDAD

### Para Desarrollo:
- La contraseña de demo es `123456` para todos los usuarios
- Se usa una clave secreta fija (cambiar en producción)

### Para Producción:
1. Cambiar `SECRET_KEY` por una clave segura
2. Implementar hashing real de contraseñas
3. Usar HTTPS
4. Configurar CORS apropiadamente
5. Usar variables de entorno seguras

## 🐛 SOLUCIÓN DE PROBLEMAS

### Error de conexión a PostgreSQL
```
psycopg2.OperationalError: could not connect to server
```
**Solución:** Verificar que PostgreSQL esté corriendo y las credenciales sean correctas.

### Error de importación de módulos
```
ModuleNotFoundError: No module named 'fastapi'
```
**Solución:** Instalar dependencias con `pip install -r requirements.txt`

### Error de permisos en PowerShell
```
execution of scripts is disabled on this system
```
**Solución:** Ejecutar `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

## 📞 SOPORTE

Para problemas técnicos:
1. Verificar logs del servidor
2. Comprobar endpoint `/health`
3. Revisar configuración de base de datos
4. Verificar que todas las dependencias estén instaladas

---
**¡El backend está listo para conectarse con el frontend React! 🚀**
