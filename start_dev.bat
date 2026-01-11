@echo off
setlocal
REM Launches backend (FastAPI) and frontend (Vite) dev servers in separate PowerShell windows.

set "REPO_ROOT=%~dp0"
set "FRONTEND_DIR=%REPO_ROOT%frontend"
set "BACKEND_DIR=%REPO_ROOT%backend"

if not exist "%FRONTEND_DIR%\package.json" (
    echo [ERROR] Frontend directory not found at "%FRONTEND_DIR%".
    exit /b 1
)

if not exist "%BACKEND_DIR%\pyproject.toml" (
    echo [ERROR] Backend directory not found at "%BACKEND_DIR%".
    exit /b 1
)

set "SCRIPTS_DIR=%REPO_ROOT%scripts"

if not exist "%SCRIPTS_DIR%\start_backend.ps1" (
    echo [ERROR] Missing scripts\start_backend.ps1.
    exit /b 1
)

if not exist "%SCRIPTS_DIR%\start_frontend.ps1" (
    echo [ERROR] Missing scripts\start_frontend.ps1.
    exit /b 1
)

echo Starting backend server window...
start "backend" powershell -NoExit -File "%SCRIPTS_DIR%\start_backend.ps1"

echo Starting frontend dev server window...
start "frontend" powershell -NoExit -File "%SCRIPTS_DIR%\start_frontend.ps1"

echo Both processes launched. Close the spawned windows to stop the servers.
endlocal
