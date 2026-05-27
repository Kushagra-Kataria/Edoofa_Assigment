@echo off
title Edoofa Voice Note Pipeline (Real-Time LangGraph)
color 0A

echo.
echo  ==================================================
echo   Edoofa Voice Note Pipeline - Real-Time Agentic
echo  ==================================================
echo.
echo   [1] Start WhatsApp Real-Time Listener (Node.js)
echo   [2] Start FastAPI LangGraph Server (Python)
echo   [3] Start Both Concurrently (Server + Listener)
echo   [4] Test Webhook Simulation (Mock Request)
echo   [5] Exit
echo.

set /p choice="  Select option (1-5): "

if "%choice%"=="1" (
    echo.
    echo  Starting WhatsApp Listener...
    echo  [First time: scan the QR code with your phone]
    echo.
    cd /d "%~dp0pipeline"
    call npm start
    pause
)

if "%choice%"=="2" (
    echo.
    echo  Starting FastAPI LangGraph Server...
    echo.
    cd /d "%~dp0pipeline"
    venv\Scripts\python.exe main.py
    pause
)

if "%choice%"=="3" (
    echo.
    echo  Starting FastAPI Server in a new window...
    start "FastAPI Server" cmd /k "cd /d "%~dp0pipeline" && venv\Scripts\python.exe main.py"
    
    echo  Waiting 3 seconds for server to bind to port 8000...
    timeout /t 3
    
    echo.
    echo  Starting WhatsApp Listener in a new window...
    start "WhatsApp Listener" cmd /k "cd /d "%~dp0pipeline" && npm start"
    
    echo  Both processes launched successfully!
    pause
)

if "%choice%"=="4" (
    echo.
    echo  Running Mock Webhook Simulation...
    echo.
    cd /d "%~dp0pipeline"
    venv\Scripts\python.exe test_webhook.py
    pause
)

if "%choice%"=="5" (
    exit
)
