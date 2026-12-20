@echo off
setlocal
chcp 65001 >NUL
cd /d "%~dp0"
title PhishFusion AI EMSI - Streamlit
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 py -3 -m venv .venv
    if errorlevel 1 goto error
)
echo [1/4] Installation des bibliotheques principales
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error
echo [2/4] Installation Streamlit et tldextract
".venv\Scripts\python.exe" -m pip install -r requirements_streamlit.txt
if errorlevel 1 goto error
if exist "models\distilbert_model\config.json" (
  echo [3/4] Modele DistilBERT detecte : installation des dependances Transformers
  ".venv\Scripts\python.exe" -m pip install -r requirements_transformers.txt
  if errorlevel 1 goto error
) else (
  echo [3/4] Aucun poids DistilBERT local : LSA/LR reste actif
)
echo [4/4] Demarrage de PhishFusion AI sur http://127.0.0.1:8501
".venv\Scripts\python.exe" -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8501 --server.headless false --browser.gatherUsageStats false
if errorlevel 1 goto error
exit /b 0
:error
echo ERREUR: consultez la ligne ci-dessus. Python 3.12 recommande pour le mode Streamlit/Transformers.
pause
exit /b 1
