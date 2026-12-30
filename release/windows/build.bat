@echo off
REM ====================================================================
REM  Uranium — Windows build (eerste bestand in deze map)
REM  Bouwt een staand Uranium.exe. Draai dit als eerste:
REM      release\windows\build.bat
REM  Resultaat: Uranium.exe in deze map (plus dist\Uranium.exe).
REM ====================================================================
setlocal
cd /d "%~dp0..\.."

echo.
echo  ⚛️  Uranium — Windows build
echo  ------------------------------

REM 1. Python controle
where python >nul 2>nul
if errorlevel 1 (
  echo  [fout] Python niet gevonden. Installeer Python 3.11+ van https://python.org
  echo         en vink "Add Python to PATH" aan.
  pause
  exit /b 1
)

REM 2. Virtuele omgeving + afhankelijkheden
if not exist .venv (
  echo  [1/4] Virtuele omgeving aanmaken...
  python -m venv .venv
)
echo  [2/4] Afhankelijkheden installeren (incl. PyInstaller)...
.venv\Scripts\python -m pip install --quiet --upgrade pip
.venv\Scripts\python -m pip install --quiet -r requirements.txt pyinstaller

REM 3. Bouw de .exe
echo  [3/4] Bouw Uranium.exe...
.venv\Scripts\python build.py
if errorlevel 1 (
  echo  [fout] Build mislukt.
  pause
  exit /b 1
)

REM 4. Kopieer het resultaat naar deze map
echo  [4/4] Kopieer resultaat naar deze map...
copy /Y "dist\Uranium.exe" "%~dp0Uranium.exe" >nul

echo.
echo  ✅ Klaar! Draai in deze map:  Uranium.exe
pause
