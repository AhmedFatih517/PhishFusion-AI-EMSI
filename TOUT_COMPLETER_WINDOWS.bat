@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >NUL
echo ======================================================
echo PHISHFUSION AI V4 - DATASETS REELS + ENTRAINEMENT
 echo ======================================================
echo L'ordinateur doit etre connecte a Internet pour telecharger les datasets.
echo Les URLs contenues dans les emails ne sont jamais visitees.
if not exist ".venv\Scripts\python.exe" (
 py -3 -m venv .venv
 if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt -r requirements_docs.txt
if errorlevel 1 goto fail
 echo.
echo [1/3] ACQUISITION et AUDIT DES DATASETS REELS
".venv\Scripts\python.exe" scripts\auto_real_pipeline.py
if errorlevel 1 goto fail
 echo.
echo [2/3] ENTRAINEMENT et METRIQUES REELLES
if exist "data\paired_reels.csv" (
 ".venv\Scripts\python.exe" train.py --mode real --email-csv data\emails_reels.csv --url-csv data\urls_reelles.csv --paired-csv data\paired_reels.csv --provenance data\provenance.json
) else (
 ".venv\Scripts\python.exe" train.py --mode real --email-csv data\emails_reels.csv --url-csv data\urls_reelles.csv --provenance data\provenance.json
)
if errorlevel 1 goto fail
 echo.
echo [3/3] RAPPORT PDF ET PRESENTATION AVEC LES VRAIS CHIFFRES
".venv\Scripts\python.exe" scripts\build_real_deliverables.py
if errorlevel 1 goto fail
 echo.
echo ===== SUCCES =====
echo Consultez le dossier docs et models.
echo Pour l'interface : LANCER_WINDOWS.bat
pause
exit /b 0
:fail
echo.
echo ===== ERREUR : un telechargement / label / etape a echoue =====
echo AUCUN resultat scientifique n'est invente.
echo Vous pouvez placer les CSV officiels dans data\raw, puis relancer.
pause
exit /b 1
