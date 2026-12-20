@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Lancez LANCER_WINDOWS.bat d'abord.
 pause
 exit /b 1
)
if not exist "data\emails_reels.csv" (
 echo MANQUE : data\emails_reels.csv (text,label avec labels audites)
 pause
 exit /b 1
)
if not exist "data\urls_iscx2016.csv" (
 echo MANQUE : data\urls_iscx2016.csv (url,label uniquement benign/phishing)
 pause
 exit /b 1
)
if not exist "data\provenance.json" (
 echo MANQUE : data\provenance.json (sources et label_audit_completed true)
 pause
 exit /b 1
)
".venv\Scripts\python.exe" scripts\verify_iscx_training.py
if errorlevel 1 goto refuse
if exist "data\paired_reels.csv" (
 ".venv\Scripts\python.exe" train.py --mode real --email-csv data\emails_reels.csv --url-csv data\urls_iscx2016.csv --paired-csv data\paired_reels.csv --provenance data\provenance.json
) else (
 ".venv\Scripts\python.exe" train.py --mode real --email-csv data\emails_reels.csv --url-csv data\urls_iscx2016.csv --provenance data\provenance.json
)
if errorlevel 1 echo ERREUR - verifier les fichiers, labels, et separations.
pause
exit /b 0
:refuse
echo Ne pas entrainer avec une provenance Kaggle incorrecte. Consulter docs\GUIDE_ISCX_ORIGINAL_FR.md
pause
exit /b 2
