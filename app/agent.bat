@echo off
rem Double-clic : demarre le modele s'il ne tourne pas, puis ouvre Qwen Code dans C:\IA-Local\atelier.
rem Pour travailler dans un projet : glisse son dossier sur cette icone.
chcp 65001 >nul
cd /d "%~dp0"
set N=0
curl -s -o NUL http://127.0.0.1:8087/health && goto pret
python outils.py memoire
echo Demarrage du modele (environ 20 secondes)...
start "Modele local" /min cmd /c .\lancer.bat
:attente
set /a N+=1
if %N% gtr 90 echo Le modele n'a pas demarre : ouvre lancer.bat pour lire l'erreur. & pause & exit /b 1
ping -n 3 127.0.0.1 >nul
curl -s -o NUL http://127.0.0.1:8087/health || goto attente
:pret
if not exist C:\IA-Local\atelier mkdir C:\IA-Local\atelier
if "%~1"=="" (cd /d C:\IA-Local\atelier) else (cd /d "%~1")
rem MSYSTEM : Qwen Code se sert alors de bash (Git) et non de cmd.
set MSYSTEM=MINGW64
if "%MODE%"=="projet" (call "%~dp0bac-a-sable\ouvrir.bat") else call qwen
pause
