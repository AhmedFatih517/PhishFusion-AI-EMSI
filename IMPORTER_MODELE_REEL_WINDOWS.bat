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
".venv\Scripts\python.exe" scripts\import_v4_model.py --auto
if not errorlevel 1 goto ok
 echo Le dossier V4 n'a pas ete detecte ou le modele n'est pas valide.
set /p SRC=Chemin complet du dossier V4 (sans le fichier) : 
set "SRC=%SRC:"=%"
".venv\Scripts\python.exe" scripts\import_v4_model.py --source "%SRC%"
if errorlevel 1 goto fail
:ok
 echo IMPORTATION TERMINEE. Lancez LANCER_WINDOWS.bat
pause
exit /b 0
:fail
 echo IMPORTATION NON TERMINEE. Le modele demo reste disponible.
pause
exit /b 1
