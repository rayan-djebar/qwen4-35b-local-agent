---
name: scripts-shell
description: Write, fix or explain scripts in Bash (Linux), PowerShell and CMD/batch (Windows). Use for any .sh, .ps1, .psm1, .bat or .cmd file, a one-liner in these languages, or a translation from one to another.
---

# Shell scripts that really run

Never hand over a script that was not checked **and** executed. Loop: write, analyse, run on a small safe case, fix, repeat until both are clean.
Ask which system will run it when it is not clear. Never test a deletion, a service or a registry change on real data: use a temporary folder and `-WhatIf` or an echo first.

Your terminal is Git Bash on Windows. Run each language with its own interpreter:

| Language | Analyse | Run from here |
|---|---|---|
| Bash | `bash -n s.sh && shellcheck s.sh` | `bash s.sh` |
| Bash, real Linux | same | `MSYS_NO_PATHCONV=1 docker run --rm --network none -v "$(cygpath -w "$PWD"):/w" -w /w debian:stable-slim bash s.sh` (only if `docker info` answers) |
| PowerShell | `powershell.exe -NoProfile -Command "Invoke-ScriptAnalyzer -Path s.ps1"` | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File s.ps1` |
| CMD | no analyser exists: test every branch | `PATH="/c/Windows/System32:$PATH" MSYS_NO_PATHCONV=1 cmd.exe /d /c '.\s.bat'` |

Without `System32` first, a .bat started from Git Bash gets the Unix `find`, `sort` and `timeout` instead of the Windows ones: `find` then walks the whole disk.

Print the exit code after each run (`echo $?`) and test the failing cases too: missing file, name with spaces, accents, empty input.

## Bash
- Start with `#!/usr/bin/env bash` and `set -euo pipefail`; quote every `"$variable"`; use `[[ ]]`, arrays for lists, `local` in functions.
- Loop over files with globs or `find ... -print0 | while IFS= read -r -d '' f`, never `for f in $(ls)`.
- One `local`/`declare` per dependent value: in `local s=$1 n=${#s}`, `n` still sees the old `s` (ShellCheck SC2318).
- `mktemp -d` with `trap 'rm -rf "$tmp"' EXIT`. LF line endings only.

## PowerShell
- This PC has Windows PowerShell 5.1: no `&&`, `||`, `??`, ternary, or `ForEach-Object -Parallel`. Say so when a script needs PowerShell 7.
- `Set-StrictMode -Version Latest` and `$ErrorActionPreference = 'Stop'`. Native programs do not throw: test `$LASTEXITCODE`.
- `[CmdletBinding()] param(...)` with types and validation, approved verbs (`Get-Verb`), objects as output instead of formatted text, `-LiteralPath` for paths, `SupportsShouldProcess` when something is changed.
- `return` and uncaptured expressions both go to the output. `@(...)` keeps one item a list. `ConvertTo-Json -Depth 10`.
- 5.1 reads a script without BOM as ANSI: with accents, save as UTF-8 **with BOM**, and set `[Console]::OutputEncoding = [Text.Encoding]::UTF8` first when it prints them.

## CMD / batch
- `@echo off`, `setlocal EnableExtensions`, CRLF line endings, `exit /b N`. `chcp 65001 >nul` before printing accents.
- File names can contain `& ^ % ! ( )`. Never `echo %name%` and never `call :label "%%f"` with one: `&` then runs the rest of the name as a command. Store it with delayed expansion off, use it with delayed expansion on:
  ```bat
  setlocal DisableDelayedExpansion
  for /f "delims=" %%f in ('dir /b /a-d /on "%~1\*.txt" 2^>nul') do (
    set "name=%%f"
    setlocal EnableDelayedExpansion
    ren "%~1\!name!" "new_!name!" && echo !name!
    endlocal
  )
  ```
  `dir /b` lists once before the loop, so renamed files are not seen again. Always test with `x & y.txt`, `100%.txt`, `wow!.txt` and `^c.txt`.
- A variable set inside a `( )` block needs `EnableDelayedExpansion` and `!var!`, but `!` in file names is then lost: enable it only where needed.
- `set "name=value"` with the quotes, `"%~1"` for arguments, `%%i` in a file and `%i` at the prompt, `call` to run another .bat, `%~dp0` for the script's folder.
- `if errorlevel 1` means 1 or more. Arithmetic is 32-bit integers (`set /a`). Beyond simple text or files, propose PowerShell.
