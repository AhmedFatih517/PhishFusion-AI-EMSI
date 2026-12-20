@echo off
setlocal
chcp 65001 >NUL
cd /d "%~dp0"
echo =======================================
echo  VALIDATION DOMAINES - URLS BRUTES V4
 echo =======================================
if not exist ".venv\Scripts\python.exe" (
 py -3 -m venv .venv
 if errorlevel 1 goto error
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error
if not exist "data\urls_reelles.csv" (
 if exist "..\PhishFusion_AI_V4\data\urls_reelles.csv" copy "..\PhishFusion_AI_V4\data\urls_reelles.csv" "data\urls_reelles.csv" >NUL
)
if not exist "data\urls_reelles.csv" (
 echo Le fichier data\urls_reelles.csv est absent.
 echo Copiez-le depuis PhishFusion_AI_V4\data avant de relancer.
 goto error
)
".venv\Scripts\python.exe" scripts\valider_domaine_modele_url.py
if errorlevel 1 goto error
 echo VALIDATION REUSSIE : voir docs\EVALUATION_DOMAINES_URL_REELLES.json
pause
exit /b 0
:error
 echo Validation non terminee: aucune mesure inventee.
pause
exit /b 1
