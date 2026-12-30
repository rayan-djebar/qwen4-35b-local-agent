@echo off
rem Appele par projet.bat, dans le dossier du projet : ouvre Qwen Code dans Docker, ou il travaille sans demander d'accord. Il ne voit que ce dossier.
for %%D in ("%SystemDrive%\" "%USERPROFILE%" "%USERPROFILE%\Desktop" "%USERPROFILE%\Documents" "%OneDrive%" "%OneDrive%\Desktop" "%OneDrive%\Documents") do if /i "%CD%"=="%%~D" (
  echo Choisis un dossier de projet precis, pas "%CD%". & exit /b 1)
docker info >nul 2>&1 && goto docker
echo Demarrage de Docker Desktop...
start "" "%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
if not exist "%ProgramFiles%\Docker\Docker\Docker Desktop.exe" start "" "%LOCALAPPDATA%\Programs\DockerDesktop\Docker Desktop.exe"
set N=0
:attente
set /a N+=1
if %N% gtr 60 echo Docker Desktop n'a pas demarre. & exit /b 1
ping -n 4 127.0.0.1 >nul
docker info >nul 2>&1 || goto attente
:docker
rem Reconstruit seulement ce qui a change ; la premiere fois prend quelques minutes.
docker build -q -t ia-locale-projet -f "%~dp0Dockerfile" "%~dp0.." || exit /b 1
echo.
echo   Tape :  /projet  puis ta demande.  Tu peux ensuite laisser la fenetre travailler seule.
echo.
docker run --rm -it --memory 3g --cpus 6 --cap-add NET_ADMIN -v "%CD%:/projet" ia-locale-projet
