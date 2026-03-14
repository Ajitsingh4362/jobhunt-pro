@echo off
title JobHunt Pro
cd /d "%~dp0"

:: Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found. Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

:: Install/check dependencies silently
echo Starting JobHunt Pro...
pip install -q matplotlib openpyxl Pillow 2>nul

:: Generate icon if not present
if not exist "assets\jobhunt.ico" (
    python icon_generator.py
)

:: Launch app
python main.py
