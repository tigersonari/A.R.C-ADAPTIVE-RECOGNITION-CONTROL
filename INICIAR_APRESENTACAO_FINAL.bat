@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo [ERRO] Ambiente .venv ausente. Leia o README.md para configurar.
    pause
    exit /b 1
)
if not exist "assets\apresentacao\manifesto.json" (
    echo [ERRO] Slides privados nao encontrados. Copie a pasta assets\apresentacao\.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" src\main.py --modo nav
pause
