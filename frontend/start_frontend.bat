@echo off
title TruthLens AI – Frontend Dev Server
echo.
echo  ==========================================
echo   TruthLens AI ^| React Frontend
echo  ==========================================
echo.

cd /d "%~dp0"

if not exist "node_modules" (
    echo [INFO] Installing node modules...
    npm install
)

echo [INFO] Starting React dev server on http://localhost:5173
echo.
npm run dev
