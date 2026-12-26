@echo off
rem Lance le modele local (API compatible OpenAI sur http://127.0.0.1:8087).
rem Ctrl+C pour l'arreter proprement : il memorise alors les experts les plus utilises.
set M=C:\IA-Local\models
C:\IA-Local\extensa-mmap-std\build\extensa.exe serve %M%\qwen4-hybride --dflash %M%\dflash2 --ctx 65536 --expert-store mmap --temp 1.0 --top-p 0.95 --top-k 20 --effort high %*
