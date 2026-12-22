@echo off
cd /d "%~dp0"
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo Python with Tkinter is required. Install standard Python for Windows.
    pause
    exit /b 1
)
where pythonw.exe >nul 2>&1
if errorlevel 1 (
    python career_desktop.py
) else (
    start "" pythonw.exe "%~dp0career_desktop.py"
)
