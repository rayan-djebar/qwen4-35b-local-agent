@echo off
call C:\IA-Local\toolchain\msvc\setup_x64.bat
set C=C:\IA-Local\toolchain\cuda\nvidia\cu13
set PATH=%C%\bin;%C%\nvvm\bin;%C%\bin\x86_64;C:\IA-Local\toolchain\cuda\ninja-1.13.2.data\scripts;%PATH%
cd /d C:\IA-Local\%1
if not exist build.ninja python configure.py --models=qwen4_moe --target-os windows --static --cuda-arch 120a --cuda-path %C% --pcre2-dir C:\IA-Local\toolchain\pcre2-static
ninja -j3 build/extensa.exe
