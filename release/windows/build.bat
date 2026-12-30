@echo off
REM ====================================================================
REM  Uranium — Windows build (eerste bestand in deze map)
REM  Bouwt een staand Uranium.exe. Draai dit als eerste:
REM      release\windows\build.bat
REM  Resultaat: Uranium.exe in deze map (plus dist\Uranium.exe).
REM
REM  Pad-onafhankelijk: alles loopt via absolute paden, dus het maakt niet
REM  uit vanwaar je het start. De repo-root wordt geverifieerd.
REM ====================================================================
setlocal enableextensions

REM --- Voer de repo-root uit het pad van dit script (release\windows) ---
REM Probeer ..\.., dan .., dan . (mooi voor verschillende structuur).
set "ROOT=%~dp0..\.."
if not exist "%ROOT%\build.py" set "ROOT=%~dp0.."
if not exist "%ROOT%\build.py" set "ROOT=%~dp0"

echo.
echo  ÔÜø´©Å  Uranium ÔÇö Windows build
echo  ------------------------------
echo  Repo-root: %ROOT%
echo.

REM --- Verifieer de repo-root (build.py moet daar zijn) ---
if not exist "%ROOT%\build.py" (
  echo  [fout] Kan de repo-root niet vinden. Expected build.py op: %ROOT%
  echo         Zorg dat dit script in release\windows zit, binnen de repo.
  echo         (Zoek in de repo naar het bestand build.py om de juiste map te vinden.)
  pause
  exit /b 1
)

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
    echo  [fout] Venu mislukt. Controleer dat %ROOT%\.venv aan te maken is.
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
