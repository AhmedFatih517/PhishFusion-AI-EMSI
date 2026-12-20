@echo off
setlocal
chcp 65001 >NUL
cd /d "%~dp0"
title PhishFusion AI - EMSI - Modèle reel
echo ================================================
echo   PhishFusion AI - REMISE COMPLETE - EMSI
echo   Ahmed FATIH - Yahya NORRI
echo ================================================
if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Preparation de Python
  py -3 -m venv .venv
  if errorlevel 1 goto error
)
echo [2/4] Installation / verification des dependances
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error
if exist "models\distilbert_model\config.json" (
  echo [3/4] Modele DistilBERT detecte : installation des dependances Transformers
  ".venv\Scripts\python.exe" -m pip install -r requirements_transformers.txt
  if errorlevel 1 goto error
) else (
  echo [3/4] Aucun poids DistilBERT local : LSA/LR reste actif
)
echo [4/4] Verification des donnees et du modele reel
".venv\Scripts\python.exe" scripts\verifier_remise_reelle.py
if errorlevel 1 goto error
echo Ouverture de http://127.0.0.1:7860
echo Ne fermez pas cette fenetre pendant l'utilisation.
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto error
exit /b 0
:error
echo ECHEC : voir le message d'erreur ci-dessus.
pause
exit /b 1
