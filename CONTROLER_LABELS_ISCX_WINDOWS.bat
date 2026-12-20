@echo off
setlocal
chcp 65001 >NUL
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 py -3 -m venv .venv
 if errorlevel 1 goto error
)
".venv\Scripts\python.exe" -m pip install numpy
if errorlevel 1 goto error
".venv\Scripts\python.exe" scripts\valider_labels_et_domaines.py
if errorlevel 1 goto error
 echo Consultez docs\AUDIT_SCIENTIFIQUE_COMPLEMENTAIRE.json
pause
exit /b 0
:error
 echo Audit non termine.
pause
exit /b 1
