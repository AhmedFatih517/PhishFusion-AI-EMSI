@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >NUL
if not exist ".venv\Scripts\python.exe" (
 py -3 -m venv .venv
 if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" scripts\sample_labels_for_manual_review.py
if errorlevel 1 goto fail
 echo Ouvrez docs\AUDIT_LABELS_A_REMPLIR.csv et completez la revue humaine.
pause
exit /b 0
:fail
pause
exit /b 1
