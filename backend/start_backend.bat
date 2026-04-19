@echo off
title TruthLens AI – Backend Server
echo.
echo  ==========================================
echo   TruthLens AI ^| FastAPI Backend
echo  ==========================================
echo.

cd /d "%~dp0"

:: Check for virtual environment
if not exist venv\Scripts\activate.bat (
    echo [INFO] Creating virtual environment...
    python -m venv venv
)

echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

:: Check if requirements are installed
python -c "import fastapi" 2>nul || (
    echo [INFO] Installing dependencies (this may take a few minutes)...
    pip install -r requirements.txt
)

:: Copy env file if not exists
if not exist ".env" (
    echo [INFO] Creating .env from template...
    copy .env.example .env
)

echo.
echo [INFO] Starting TruthLens AI Backend on http://localhost:8000
echo [INFO] API Docs: http://localhost:8000/docs
echo.
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
