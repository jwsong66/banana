@echo off
chcp 65001 > nul
cls
echo ========================================
echo     Banana Adventure - Quick Start
echo ========================================
echo.

cd /d "%~dp0"

echo [1/4] Checking environment...
docker --version >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo ERROR: Docker not found
    echo Please install Docker Desktop first
    pause
    exit /b 1
)

echo [2/4] Starting Docker containers...
docker-compose up -d

if %ERRORLEVEL% neq 0 (
    echo ERROR: Docker compose failed
    echo Make sure Docker Desktop is running
    pause
    exit /b 1
)

echo Waiting for Neo4j to start (10 seconds)...
timeout /t 10 /nobreak >nul

echo [3/4] Starting VS Code...
start "" code .

echo [4/4] Displaying service information...
echo.
echo ========================================
echo        SERVICE INFORMATION
echo ========================================
echo Frontend:    http://localhost:3000
echo Backend API: http://localhost:5000
echo Neo4j Browser: http://localhost:7474
echo.
echo Neo4j Login:
echo   Username: neo4j
echo   Password: banana123
echo.
echo ========================================
echo        NEXT STEPS
echo ========================================
echo 1. Open terminal in VS Code (Ctrl+`)
echo 2. Start backend: cd backend && python run.py
echo 3. Start frontend: cd frontend && npm run dev
echo.
pause