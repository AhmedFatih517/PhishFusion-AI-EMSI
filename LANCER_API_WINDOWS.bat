@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Lancez d'abord LANCER_WINDOWS.bat.
 pause
 exit /b 1
)
echo API FastAPI identique, port secondaire : http://127.0.0.1:8000/docs
".venv\Scripts\python.exe" -m uvicorn server:app --host 127.0.0.1 --port 8000
pause
