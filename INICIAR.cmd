@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel% equ 0 (
    py -3.13 main.py
) else (
    "%LocalAppData%\Programs\Python\Python313\python.exe" main.py
)
if errorlevel 1 pause
