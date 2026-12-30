@echo off
REM ====================================================================
REM  Uranium — Windows build
REM  Bouwt een staand Uranium.exe.
REM
REM  Drie manieren om de repo te vinden:
REM    1. Als argument:        build.bat "C:\pad\naar\repo"
REM    2. Automatisch:         zoekt omhoog vanaf dit script
REM    3. Interactief:         als dat faalt, vraagt hij het pad
REM
REM  Resultaat: Uranium.exe in deze map (plus dist\Uranium.exe).
REM ====================================================================
setlocal enableextensions

echo.
echo  ÔÜø´©Å  Uranium ÔÇö Windows build
echo  ------------------------------

REM --- 1. Repo-pad als argument: build.bat "C:\pad\naar\repo" ---
if not "%~1"=="" (
    set "ROOT=%~1"
    goto :verify
)

REM --- 2. Automatisch omhoog-zoeken ---
set "CUR=%~dp0"
set "COUNT=0"
set "ROOT="

:loop
if exist "%CUR%build.py" (
    set "ROOT=%CUR%"
    goto :verify
)
set "CUR=%CUR%.."
set /A COUNT+=1
if %COUNT% LSS 20 goto :loop

:verify
if exist "%ROOT%build.py" goto :found

REM --- 3. Interactief: vraag het pad ---
echo  [fout] build.py niet gevonden vanaf: %~dp0
echo.
echo  Het script zoekt omhoog, maar vindt de repo niet. Geef het complete
echo  pad naar de repo-root ^(de map waar build.py in zit^) op.
echo  Voorbeeld: C:\Users\jouwnaam\Downloads\idk-okay
echo.
set "ROOT="
set /P "ROOT=Repo-pad: "
if "%ROOT%"=="" goto :norepo

if exist "%ROOT%build.py" goto :found

:norepo
echo.
echo  [fout] Geen valide repo-pad. build.py moet in de repo-root zitten.
echo         Controleer het pad en probeer opnieuw.
pause
exit /b 1

:found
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
    echo  [fout] Venv mislukt.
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

REM --- 3. Bouw de .exe ---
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
