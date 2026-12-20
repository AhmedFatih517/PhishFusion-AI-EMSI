@echo off
setlocal
cd /d "%~dp0"
if exist "models\bundle.joblib" copy /Y "models\bundle.joblib" "models\bundle_avant_entrainement.joblib"
if exist "models\metrics.json" copy /Y "models\metrics.json" "models\metrics_avant_entrainement.json"
pause
