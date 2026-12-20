@echo off
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python is not installed. Install Python 3.14 from python.org, then run this again.
    pause
    exit /b 1
)

if not exist ".env" (
    echo.
    echo No .env file found.
    echo Copy .env.example to .env, paste your OpenRouter key into it, then run this again.
    pause
    exit /b 1
)

if not exist ".venv\installed.flag" (
    echo Setting up for the first time. This can take several minutes and needs internet...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo Setup failed. Check your internet connection and try again.
        pause
        exit /b 1
    )
    echo done > .venv\installed.flag
) else (
    call .venv\Scripts\activate.bat
)

streamlit run app.py
pause