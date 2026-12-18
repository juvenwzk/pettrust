@echo off
rem PetTrust launcher wrapper.
rem Keep this file ASCII-only and free of labels/blocks: it must run even if
rem the file is checked out with LF line endings or a non-GBK code page.
rem All real logic lives in scripts\start.ps1 (UTF-8 with BOM).
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start.ps1"
if errorlevel 1 pause
endlocal
