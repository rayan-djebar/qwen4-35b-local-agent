@echo off
rem Projet autonome : glisse un dossier sur cette icone. L'IA y travaille seule, enfermee dans Docker (elle ne voit que ce dossier).
rem Sans dossier, le projet va dans C:\IA-Local\projets\<date>.
set MODE=projet
if not "%~1"=="" call "%~dp0agent.bat" "%~1" & exit /b
for /f %%T in ('powershell -NoProfile -c "Get-Date -Format yyyy-MM-dd_HH-mm"') do set D=C:\IA-Local\projets\%%T
mkdir "%D%"
call "%~dp0agent.bat" "%D%"
