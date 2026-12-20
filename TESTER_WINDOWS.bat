@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Lancez d'abord LANCER_WINDOWS.bat & pause & exit /b 1)
".venv\Scripts\python.exe" -m pytest tests -v
pause
