
@echo off
setlocal
title BillSaathi Setup and Launcher

cd /d "%~dp0"

echo ==========================================
echo          BILL SAATHI LAUNCHER
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python is not installed.
    echo Install Python 3.11 or newer and try again.
    pause
    exit /b 1
)

where node >nul 2>nul
if errorlevel 1 (
    echo ERROR: Node.js is not installed.
    echo Install Node.js 20.19 or newer and try again.
    pause
    exit /b 1
)

where npm >nul 2>nul
if errorlevel 1 (
    echo ERROR: npm is not available.
    pause
    exit /b 1
)

echo [1/5] Checking Python environment...
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 goto error
)

echo [2/5] Installing backend dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error

echo [3/5] Checking Gemini API configuration...
if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo Created .env. Add your Gemini API key to it.
        notepad ".env"
        echo Save the API key, close Notepad, then continue.
        pause
    ) else (
        echo ERROR: .env.example is missing.
        goto error
    )
)

echo [4/5] Installing frontend dependencies...
if not exist "frontend\node_modules" (
    cd frontend
    call npm install
    if errorlevel 1 goto error
    cd ..
)

echo [5/5] Starting BillSaathi...
start "BillSaathi Backend" cmd /k "cd /d "%~dp0" && .venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

start "BillSaathi Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

timeout /t 5 /nobreak >nul
start http://localhost:5173

echo.
echo BillSaathi startup completed.
echo Keep both terminal windows open.
pause
exit /b 0

:error
echo.
echo Setup failed. Check the error messages above.
pause
exit /b 1
