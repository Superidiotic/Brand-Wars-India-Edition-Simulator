@echo off
title BRAND WARS: INDIA EDITION
cd /d "%~dp0"

set "PYTHON_EXE=C:\Users\bhaga\AppData\Local\Python\pythoncore-3.15-64\python.exe"
if not exist "%PYTHON_EXE%" (
    where python >nul 2>nul
    if %errorlevel%==0 (
        set "PYTHON_EXE=python"
    ) else (
        where py >nul 2>nul
        if %errorlevel%==0 (
            set "PYTHON_EXE=py"
        ) else (
            echo Python was not found on this system. Please install Python 3.11+ and try again.
            pause
            exit /b 1
        )
    )
)

echo Checking required packages...
"%PYTHON_EXE%" -c "import streamlit, pandas, numpy, plotly, openpyxl" >nul 2>nul
if %errorlevel% neq 0 (
    echo Installing missing dependencies...
    "%PYTHON_EXE%" -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo Starting BRAND WARS: INDIA EDITION...
"%PYTHON_EXE%" -m streamlit run app.py
pause
