@echo off
chcp 65001 >nul
echo ========================================
echo   Starting Graduate Work Project
 echo ========================================
echo.

set BACKEND_DIR=%~dp0backend\src
set FRONTEND_DIR=%~dp0frontend
set HIVISION_DIR=%~dp0HivisionIDPhotos-1.3.1

REM Start Backend (uvicorn)
echo [1/4] Starting Backend Server...
start "Backend Server" cmd /k "cd /d "%BACKEND_DIR%" && call conda activate python-web && python -m uvicorn main:app --reload"

REM Start Celery Worker
echo [2/4] Starting Celery Worker...
start "Celery Worker" cmd /k "cd /d "%BACKEND_DIR%" && call conda activate python-web && python -m celery -A core.celery_config worker --loglevel=info --pool=solo"

REM Start Hivision ID Photos API
echo [3/4] Starting Hivision ID Photos API...
start "Hivision ID Photos API" cmd /k "cd /d "%HIVISION_DIR%" && call conda activate python-web && python deploy_api.py"

REM Start Frontend (npm run dev)
echo [4/4] Starting Frontend Dev Server...
start "Frontend Dev Server" cmd /k "cd /d "%FRONTEND_DIR%" && npm run dev"

echo.
echo ========================================
echo   All services started!
echo ========================================
echo Backend:    http://localhost:8000
echo Hivision API: http://localhost:8080
echo Frontend:   http://localhost:3000 (or next available port)
echo.
echo Press any key to exit this window...
pause >nul