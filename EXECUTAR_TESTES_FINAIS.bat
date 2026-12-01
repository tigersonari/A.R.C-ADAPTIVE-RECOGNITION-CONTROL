@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo [ERRO] Ambiente .venv ausente. Leia o README.md para criar e instalar dependencias.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m unittest discover -s tests -v
if errorlevel 1 (
    echo [ATENCAO] Ha testes falhando. Salve a saida e confira os erros.
) else (
    echo Testes automatizados concluidos. Confira a contagem no terminal.
)
pause
