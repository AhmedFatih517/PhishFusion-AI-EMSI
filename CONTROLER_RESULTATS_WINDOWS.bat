@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >NUL
if not exist ".venv\Scripts\python.exe" (
 py -3 -m venv .venv
 if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" scripts\check_scientific_integrity.py
if errorlevel 1 goto fail
 echo Rapport de controle: docs\CONTROLE_SCIENTIFIQUE.json
pause
exit /b 0
:fail
pause
exit /b 1
