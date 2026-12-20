@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Lancez LANCER_WINDOWS.bat d'abord.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" train.py --mode demo
pause
