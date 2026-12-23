@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Follow the setup instructions in README.md. >&2
    exit /b 1
)

".venv\Scripts\python.exe" "run.py"
exit /b %errorlevel%
