@echo off
REM ===================================================
REM SCRIPT DE INICIO DEL BACKEND HR SYSTEM (Windows)
REM ===================================================

echo 🚀 Iniciando HR Login System Backend...

REM Verificar si existe el entorno virtual
if not exist "venv" (
    echo 📦 Creando entorno virtual...
    python -m venv venv
)

REM Activar entorno virtual
echo 🔧 Activando entorno virtual...
call venv\Scripts\activate.bat

REM Instalar dependencias
echo 📚 Instalando dependencias...
pip install -r requirements.txt

REM Verificar archivo .env
if not exist ".env" (
    echo ⚠️  Archivo .env no encontrado. Copiando desde .env.example...
    copy .env.example .env
    echo 📝 Por favor edita el archivo .env con tu configuración
)

REM Iniciar servidor
echo 🌐 Iniciando servidor FastAPI...
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pause
