@echo off
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo  Python niet gevonden. Installeer Python 3.11+ van https://python.org
  echo  en vink "Add Python to PATH" aan bij het installeren.
  echo.
  pause
  exit /b 1
)
if not exist .venv (
  echo  Eerste keer: virtuele omgeving aanmaken...
  python -m venv .venv
)
.venv\Scripts\python -m pip install -q -r requirements.txt
.venv\Scripts\python run.py
pause
