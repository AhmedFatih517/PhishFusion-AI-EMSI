@echo off
setlocal
chcp 65001 >NUL
cd /d "%~dp0"
title PhishFusion AI - DistilBERT - entraînement local
echo ======================================================
echo DISTILBERT - ENTRAINEMENT LOCAL (CPU POSSIBLEMENT LENT)
echo Recommande : notebook notebooks\PhishFusion_AI_DistilBERT_Training.ipynb sur Google Colab GPU.
echo Aucun lien contenu dans les e-mails ne sera visite.
echo ======================================================
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 goto err
)
".venv\Scripts\python.exe" -m pip install -r requirements_transformers.txt
if errorlevel 1 goto err
".venv\Scripts\python.exe" scripts\train_distilbert.py --max-samples 0 --epochs 3 --batch-size 4 --max-length 192 --lr 2e-5 --patience 1
if errorlevel 1 goto err
echo TERMINE - consulter models\distilbert_metrics.json
pause
exit /b 0
:err
echo ECHEC - voir le message ci-dessus.
pause
exit /b 1
