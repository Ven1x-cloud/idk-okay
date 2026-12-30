@echo off
REM ====================================================================
REM  Uranium — Windows build (eerste bestand in deze map)
REM  Bouwt een staand Uranium.exe. Draai dit als eerste:
REM      release\windows\build.bat
REM  Resultaat: Uranium.exe in deze map (plus dist\Uranium.exe).
REM
REM  Robuust: zoekt OMHOOG in de mapstructuur tot build.py gevonden is.
REM  Dus het maakt niet uit waar je de repo hebt uitgepakt.
REM ====================================================================
setlocal enableextensions

REM --- Zoek omhoog naar de repo-root (waar build.py zit) ---
set "CUR=%~dp0"
set "COUNT=0"
set "ROOT="

:loop
if exist "%CUR%build.py" (
    set "ROOT=%CUR%"
    goto :done
)
set "CUR=%CUR%.."
set /A COUNT+=1
if %COUNT% LSS 20 goto :loop

:done
echo.
echo  ÔÜø´©Å  Uranium ÔÇö Windows build
echo  ------------------------------

if not defined ROOT (
  echo  [fout] build.py niet gevonden vanaf: %~dp0
  echo         Het script zoekt 20 niveaus omhoog — controleer waar je de
  echo         repo hebt uitgepakt. build.py moet in de repo-root zitten.
  pause
  exit /b 1
)

echo  Repo-root: %ROOT%
echo.

REM --- 1. Python controle ---
where python >nul 2>nul
if errorlevel 1 (
  echo  [fout] Python niet gevonden. Installeer Python 3.11+ van https://python.org
  echo         en vink "Add Python to PATH" aan.
  pause
  exit /b 1
)

REM --- 2. Virtuele omgeving + afhankelijkheden (absoluut pad) ---
if not exist "%ROOT%\.venv\Scripts\python.exe" (
  echo  [1/4] Virtuele omgeving aanmaken op: %ROOT%\.venv
  python -m venv "%ROOT%\.venv"
  if errorlevel 1 (
    echo  [fout] Venv mislukt. Controleer dat %ROOT%\.venv aan te maken is.
    pause
    exit /b 1
  )
)
echo  [2/4] Afhankelijkheden installeren (incl. PyInstaller)...
"%ROOT%\.venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
"%ROOT%\.venv\Scripts\python.exe" -m pip install --quiet -r "%ROOT%\requirements.txt" pyinstaller
if errorlevel 1 (
  echo  [fout] Afhankelijkheden installeren mislukt.
  pause
  exit /b 1
)

REM --- 3. Bouw de .exe (absoluut pad) ---
echo  [3/4] Bouw Uranium.exe...
"%ROOT%\.venv\Scripts\python.exe" "%ROOT%\build.py"
if errorlevel 1 (
  echo  [fout] Build mislukt.
  pause
  exit /b 1
)

REM --- 4. Kopieer het resultaat naar deze map ---
echo  [4/4] Kopieer resultaat naar deze map...
copy /Y "%ROOT%\dist\Uranium.exe" "%~dp0Uranium.exe" >nul

echo.
echo  ✅ Klaar! Draai in deze map:  Uranium.exe
pause
