@echo off
setlocal
chcp 65001 >NUL
cd /d "%~dp0"
echo ========================================
echo  IMPORT ISCX-URL2016 - FICHIERS LOCAUX
 echo ========================================
if not exist ".venv\Scripts\python.exe" (
 echo Lancez LANCER_WINDOWS.bat avant cet import.
 pause
 exit /b 1
)
set "RAW=data\raw\iscx2016"
if exist "%RAW%\ISCX-URL2016.csv" (
 ".venv\Scripts\python.exe" scripts\prepare_iscx2016.py --combined "%RAW%\ISCX-URL2016.csv" --out data\urls_iscx2016.csv
 goto end
)
if exist "%RAW%\Benign_list_big_final.csv" if exist "%RAW%\phishing_dataset.csv" (
 ".venv\Scripts\python.exe" scripts\prepare_iscx2016.py --benign "%RAW%\Benign_list_big_final.csv" --phishing "%RAW%\phishing_dataset.csv" --out data\urls_iscx2016.csv
 goto end
)
if exist "data\Benign_list_big_final.csv" if exist "data\phishing_dataset.csv" (
 ".venv\Scripts\python.exe" scripts\prepare_iscx2016.py --benign "data\Benign_list_big_final.csv" --phishing "data\phishing_dataset.csv" --out data\urls_iscx2016.csv
 goto end
)
echo FICHIERS ISCX ABSENTS : telechargez-les depuis UNB puis copiez-les dans %RAW%
echo Accepte : ISCX-URL2016.csv (url,type) ou benign et phishing separes.
echo Ne confondez pas un CSV de variables numeriques avec une liste d'URL brutes.
:end
if errorlevel 1 echo ECHEC: verifier le format original des CSV et relire le guide.
echo.
echo ATTENTION : La verification du fichier original et des labels ne se fait pas automatiquement.
echo Lire docs\GUIDE_ISCX_ORIGINAL_FR.md avant tout nouveau rapport scientifique.
pause
