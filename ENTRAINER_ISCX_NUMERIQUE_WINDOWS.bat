@echo off
setlocal
chcp 65001 >NUL
cd /d "%~dp0"
title Benchmark ISCX-URL2016 - 79 caracteristiques

echo ===============================================
echo   ISCX-URL2016 - BENCHMARK NUMERIQUE OFFLINE
 echo ===============================================
echo Les fichiers All.csv contiennent 79 features, PAS les URL brutes.
if not exist "data\raw\iscx2016\All.csv" (
 echo [ERREUR] Copiez All.csv dans data\raw\iscx2016
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
 py -3 -m venv .venv
 if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" scripts\benchmark_iscx_features.py --input data\raw\iscx2016\All.csv --out models\iscx_feature_benchmark
if errorlevel 1 goto fail
echo.
echo [SUCCES] Ouvrez l'application et l'onglet Benchmark ISCX.
echo Les modeles de detection URL brutes restent separes.
pause
exit /b 0
:fail
echo [ECHEC] Verifiez les erreurs ci-dessus.
pause
exit /b 1
