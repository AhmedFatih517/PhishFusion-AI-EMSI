@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Lancez LANCER_WINDOWS.bat une premiere fois.
 pause
 exit /b 1
)
echo ETAPE DE PREPARATION - labels NON verifies. Aucun entrainement automatique.
".venv\Scripts\python.exe" scripts\prepare_public_email_candidates.py
if errorlevel 1 echo ERREUR : verifier la connexion Internet ou le site source.
pause
