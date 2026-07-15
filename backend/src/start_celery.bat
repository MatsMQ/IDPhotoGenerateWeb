d:\vitrual pc\PYTHON DOC\Graduate_Work\start_celery.bat
@echo off
echo ========================================
echo Starting Celery Worker
echo ========================================
echo.
cd /d "d:\vitrual pc\PYTHON DOC\Graduate_Work\src"
echo Current directory: %CD%
echo.
echo First, let's test task discovery...
python test_celery_tasks.py
echo.
echo ========================================
echo Now starting Celery worker...
echo ========================================
celery -A core.celery_config worker --loglevel=info --pool=solo
pause