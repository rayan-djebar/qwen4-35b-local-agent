@echo off
rem Lance le modele local (API compatible OpenAI sur http://127.0.0.1:8087). Il reflechit avant de repondre (--effort high).
rem Ctrl+C pour l'arreter proprement : il memorise alors les experts les plus utilises.
set M=C:\IA-Local\models
if "%MODELE%"=="" set MODELE=swift-nvfp4
C:\IA-Local\extensa-mmap-std\build\extensa.exe serve %M%\%MODELE% --dflash %M%\dflash2 --ctx 131072 --expert-store mmap --temp 1.0 --top-p 0.95 --top-k 20 --effort high %*
