@echo off
REM ====================================================================
REM  Uranium — launcher (Windows)
REM
REM  Haalt ZELF de juiste branch van GitHub op (via Git), dan start de app.
REM  De app regelt verder alles: venv, afhankelijkheden, Ollama, model,
REM  bureaublad-icoon/shortcut, en start dan de tkinter-GUI.
REM
REM  Je hoeft alleen Python 3.11+ en Git te hebben. Draai dit script
REM  (of dubbelklik) — het klont de juiste branch en start de app.
REM
REM  Argumenten (allemaal optioneel):
REM    build.bat [branch] [repo-url] [werkmap]
REM    voorbeeld:  build.bat
REM                build.bat arena/4bf0ae79-idk-okay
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
echo  ÔÜø´©Å  Uranium — starten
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

REM --- 2. Clone of update de juiste branch ---
if exist "%WORK%\.git" (
  echo  [1/3] Repo aanwezig — updaten van GitHub...
  git -C "%WORK%" fetch origin "%BRANCH%"
  if errorlevel 1 (
    echo  [fout] Kon de repo niet ophalen. Controleer je Git-auth / internet.
    pause
    exit /b 1
  )
  git -C "%WORK%" checkout "%BRANCH%" 2>nul || git -C "%WORK%" checkout -b "%BRANCH%" "origin/%BRANCH%"
  git -C "%WORK%" pull origin "%BRANCH%"
) else (
  echo  [1/3] Clone de juiste branch van GitHub...
  git clone --branch "%BRANCH%" "%REPO_URL%" "%WORK%"
  if errorlevel 1 (
    echo  [fout] Clone mislukt. Controleer je Git-auth ^(private repo?^) / internet.
    echo         Als de repo privé is, zorg dat je in Git ingelogd bent.
    pause
    exit /b 1
  )
)

REM --- 3. Python controle ---
where python >nul 2>nul
if errorlevel 1 (
  echo  [fout] Python niet gevonden. Installeer Python 3.11+ van https://python.org
  echo         en vink "Add Python to PATH" aan.
  pause
  exit /b 1
)

echo  [2/3] App starten — regelt zelf de omgeving ^(venv + Ollama^)...
echo  [3/3] Eerste start kan even duren. Een icoontje verschijnt op het bureaublad.
echo.

REM --- 4. Start de app (bootstrap regelt venv + deps + Ollama + shortcut) ---
cd /d "%WORK%"
python uranium.py

echo.
echo  (App eindigde — sluit het venster als je klaar bent.)
pause
