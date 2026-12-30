@echo off
REM ====================================================================
REM  Uranium — Windows build (haalt de repo zelf van GitHub via Git)
REM
REM  Geef je Git-authenticatie al goed (github.com). Het script:
REM    1. Clone/update de repo van GitHub naar een werkmap
REM    2. Checkt out de juiste branch
REM    3. Bouwt Uranium.exe
REM    4. Legt Uranium.exe in deze map
REM
REM  Argumenten (allemaal optioneel):
REM    build.bat [branch] [repo-url] [werkmap]
REM    voorbeeld:  build.bat
REM                 build.bat arena/4bf0ae79-idk-okay
REM ====================================================================
setlocal enableextensions

REM --- Configuratie (defaults, overridbaar via argumenten) ---
set "BRANCH=%~1"
if "%BRANCH%"=="" set "BRANCH=arena/4bf0ae79-idk-okay"
set "REPO_URL=%~2"
if "%REPO_URL%"=="" set "REPO_URL=https://github.com/Ven1x-cloud/idk-okay.git"
set "WORK=%~3"
if "%WORK%"=="" set "WORK=%~dp0uranium-build"

echo.
echo  ÔÜø´©Å  Uranium ÔÇö Windows build
echo  --------------------------------------------------
echo  Repo:     %REPO_URL%
echo  Branch:   %BRANCH%
echo  Werkmap:  %WORK%
echo.

REM --- 1. Git controle ---
where git >nul 2>nul
if errorlevel 1 (
  echo  [fout] Git niet gevonden. Installeer Git van https://git-scm.com
  echo         en probeer opnieuw.
  pause
  exit /b 1
)

REM --- 2. Clone of update de repo ---
if exist "%WORK%\.git" (
  echo  [1/5] Repo aanwezig — updaten van GitHub...
  git -C "%WORK%" fetch origin "%BRANCH%"
  if errorlevel 1 (
    echo  [fout] Kon de repo niet ophalen. Controleer je Git-auth / internet.
    pause
    exit /b 1
  )
  git -C "%WORK%" checkout "%BRANCH%" 2>nul || git -C "%WORK%" checkout -b "%BRANCH%" "origin/%BRANCH%"
  git -C "%WORK%" pull origin "%BRANCH%"
) else (
  echo  [1/5] Clone de repo van GitHub...
  git clone --branch "%BRANCH%" "%REPO_URL%" "%WORK%"
  if errorlevel 1 (
    echo  [fout] Clone mislukt. Controleer je Git-auth ^(private repo?^) / internet.
    echo         Als de repo privé is, zorg dat je in Git ingelogd bent.
    pause
    exit /b 1
  )
)

set "ROOT=%WORK%"

REM --- 3. Python controle ---
where python >nul 2>nul
if errorlevel 1 (
  echo  [fout] Python niet gevonden. Installeer Python 3.11+ van https://python.org
  echo         en vink "Add Python to PATH" aan.
  pause
  exit /b 1
)

REM --- 4. Virtuele omgeving + afhankelijkheden (absoluut pad) ---
if not exist "%ROOT%\.venv\Scripts\python.exe" (
  echo  [2/5] Virtuele omgeving aanmaken op: %ROOT%\.venv
  python -m venv "%ROOT%\.venv"
  if errorlevel 1 (
    echo  [fout] Venv mislukt.
    pause
    exit /b 1
  )
)
echo  [3/5] Afhankelijkheden installeren (incl. PyInstaller)...
"%ROOT%\.venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
"%ROOT%\.venv\Scripts\python.exe" -m pip install --quiet -r "%ROOT%\requirements.txt" pyinstaller
if errorlevel 1 (
  echo  [fout] Afhankelijkheden installeren mislukt.
  pause
  exit /b 1
)

REM --- 5. Bouw de .exe ---
echo  [4/5] Bouw Uranium.exe...
"%ROOT%\.venv\Scripts\python.exe" "%ROOT%\build.py"
if errorlevel 1 (
  echo  [fout] Build mislukt.
  pause
  exit /b 1
)

REM --- 6. Kopieer het resultaat naar deze map ---
echo  [5/5] Kopieer resultaat naar deze map...
copy /Y "%ROOT%\dist\Uranium.exe" "%~dp0Uranium.exe" >nul

echo.
echo  ✅ Klaar! Draai in deze map:  Uranium.exe
pause
