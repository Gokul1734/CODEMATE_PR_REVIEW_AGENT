@echo off
REM PR Review Agent Startup Script for Windows
REM This script helps you get the PR Review Agent running quickly on Windows

title PR Review Agent

echo 🚀 PR Review Agent - Windows Startup Script
echo ===============================================
echo.

REM Check if Docker is installed
where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Docker not found. Please install Docker Desktop first.
    echo https://docs.docker.com/desktop/windows/
    pause
    exit /b 1
)

where docker-compose >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Docker Compose not found. Please install Docker Desktop first.
    pause
    exit /b 1
)

echo [SUCCESS] Docker and Docker Compose are installed

REM Check if .env file exists
if not exist .env (
    echo [WARNING] .env file not found
    if exist env.example (
        echo [INFO] Creating .env from env.example...
        copy env.example .env >nul
        echo [WARNING] Please edit .env file with your tokens before continuing
        echo.
        echo Opening .env file for editing...
        start notepad .env
        echo Press any key after configuring your tokens...
        pause >nul
    ) else (
        echo [ERROR] No env.example file found
        pause
        exit /b 1
    )
) else (
    echo [SUCCESS] .env file found
)

:menu
echo.
echo Choose an option:
echo 1) Start services
echo 2) Stop services
echo 3) Restart services
echo 4) Show status
echo 5) Show logs
echo 6) Health check
echo 7) Setup development environment
echo 8) Open in browser
echo 9) Clean up
echo 0) Exit
echo.
set /p choice="Enter your choice [0-9]: "

if "%choice%"=="1" goto start_services
if "%choice%"=="2" goto stop_services
if "%choice%"=="3" goto restart_services
if "%choice%"=="4" goto show_status
if "%choice%"=="5" goto show_logs
if "%choice%"=="6" goto health_check
if "%choice%"=="7" goto setup_dev
if "%choice%"=="8" goto open_browser
if "%choice%"=="9" goto cleanup
if "%choice%"=="0" goto exit
echo [ERROR] Invalid option. Please choose 0-9.
goto menu

:start_services
echo [INFO] Starting PR Review Agent services...
docker-compose pull
docker-compose up -d --build
if %errorlevel% equ 0 (
    echo [SUCCESS] Services started successfully!
    echo.
    echo 🌐 Access URLs:
    echo    Frontend: http://localhost:3000
    echo    Backend API: http://localhost:8000
    echo    API Docs: http://localhost:8000/api/docs
    echo.
) else (
    echo [ERROR] Failed to start services
    echo Check logs with option 5
)
goto continue

:stop_services
echo [INFO] Stopping PR Review Agent services...
docker-compose down
echo [SUCCESS] Services stopped
goto continue

:restart_services
echo [INFO] Restarting PR Review Agent services...
docker-compose down
timeout /t 2 >nul
docker-compose up -d --build
if %errorlevel% equ 0 (
    echo [SUCCESS] Services restarted successfully!
) else (
    echo [ERROR] Failed to restart services
)
goto continue

:show_status
echo [INFO] Service status:
docker-compose ps
goto continue

:show_logs
echo [INFO] Showing recent logs...
docker-compose logs --tail=50
goto continue

:health_check
echo [INFO] Performing health check...
curl -f http://localhost:8000/api/health >nul 2>nul
if %errorlevel% equ 0 (
    echo [SUCCESS] Backend is healthy
) else (
    echo [WARNING] Backend health check failed
)

curl -f http://localhost:3000 >nul 2>nul
if %errorlevel% equ 0 (
    echo [SUCCESS] Frontend is healthy
) else (
    echo [WARNING] Frontend health check failed
)
goto continue

:setup_dev
echo [INFO] Setting up development environment...

REM Check if Python is installed
where python >nul 2>nul
if %errorlevel% equ 0 (
    echo [INFO] Installing Python dependencies...
    pip install -r requirements.txt
    echo [SUCCESS] Python dependencies installed
) else (
    echo [WARNING] Python not found, skipping Python setup
)

REM Check if Node.js is installed
where npm >nul 2>nul
if %errorlevel% equ 0 (
    echo [INFO] Installing Node.js dependencies...
    cd FRONTEND
    npm install
    cd ..
    echo [SUCCESS] Node.js dependencies installed
) else (
    echo [WARNING] npm not found, skipping Node.js setup
)

echo [SUCCESS] Development environment setup complete!
echo.
echo To run in development mode:
echo Backend: python -m uvicorn api.main:app --reload --port 8000
echo Frontend: cd FRONTEND ^&^& npm run dev
goto continue

:open_browser
echo [INFO] Opening PR Review Agent in browser...
start http://localhost:3000
start http://localhost:8000/api/docs
goto continue

:cleanup
echo [INFO] Cleaning up containers and volumes...
docker-compose down -v --remove-orphans
docker system prune -f
echo [SUCCESS] Cleanup complete
goto continue

:continue
echo.
echo Press any key to return to menu...
pause >nul
goto menu

:exit
echo Goodbye! 👋
exit /b 0
