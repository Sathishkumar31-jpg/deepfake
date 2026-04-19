@echo off
REM TruthLens AI - Deep Analysis Feature Setup Checklist (Windows)

setlocal enabledelayedexpansion

echo ==================================================
echo TruthLens AI Deep Analysis - Setup Checklist
echo ==================================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.9+
    exit /b 1
)
echo.

REM Install backend dependencies
echo Installing backend dependencies...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    cd ..
    exit /b 1
)
echo Dependencies installed successfully
echo.

REM Check models
echo Verifying LLM modules...
python -c "from models.llm_analyzer import LLMAnalyzer; print('LLM Analyzer loaded')" >nul 2>&1
if errorlevel 1 (
    echo WARNING: LLM Analyzer import warning (will be loaded at runtime)
) else (
    echo LLM Analyzer verified
)
echo.

REM Go back to root
cd ..

REM Check frontend
echo Checking frontend...
call npm --version >nul 2>&1
if errorlevel 1 (
    echo WARNING: Node.js/npm not found. Frontend will not work.
    echo Please install from: https://nodejs.org/
) else (
    echo Frontend environment ready
)
echo.

echo ==================================================
echo SETUP COMPLETE!
echo ==================================================
echo.
echo Start the application:
echo.
echo 1. Backend (Terminal 1):
echo    cd backend
echo    python main.py
echo.
echo 2. Frontend (Terminal 2):
echo    cd frontend
echo    npm install
echo    npm run dev
echo.
echo 3. Open Browser:
echo    http://localhost:5173
echo.
echo 4. Upload content and view results with:
echo    - AI percentage
echo    - Real percentage  
echo    - Fake percentage
echo    - Bar charts and detailed analysis
echo.
echo ==================================================
echo DOCUMENTATION:
echo   - DEEP_ANALYSIS_GUIDE.md (full guide)
echo   - IMPLEMENTATION_SUMMARY.md (quick summary)
echo   - README.md (project overview)
echo ==================================================
echo.
pause
