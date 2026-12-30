@echo off
REM ====================================================================
REM  Uranium — launcher (Windows)
REM
REM  De app regelt alles zelf bij eerste start:
REM    - maak een virtuele omgeving (.venv)
REM    - installeer de afhankelijkheden
REM    - haal Ollama + model op
REM    - maak een bureaublad-shortcut met icoon
REM    - start de tkinter-GUI
REM
REM  Je hoeft alleen Python 3.11+ te hebben. Draai dit script (of dubbelklik
REM  het) — het zoekt zelf de repo-root en start de app.
REM
REM  Argumenten (optioneel):
REM    build.bat [repo-pad]
REM    voorbeeld:  build.bat
REM                build.bat C:\Users\jouw\Downloads\idk-okay
REM ====================================================================
setlocal enableextensions

REM --- Zoek de repo-root (waar uranium.py + build.py in zitten) ---
set "STARTDIR=%~dp0"
set "ROOT="
for /f "delims=" %%I in ('dir /b /s "%STARTDIR%*.py" 2^>nul ^| findstr /r /c:"\\uranium\.py$"') do (
    if not defined ROOT set "ROOT=%%~dpI"
)
if not defined ROOT (
    REM Fallback: 3 niveaus omhoog
    for %%A in ("%STARTDIR:~0,-1%") do (
        for %%B in ("%%~dpA") do (
            for %%C in ("%%~dpB") do set "ROOT=%%~dpC"
        )
    )
    set "ROOT=%ROOT:~0,-1%"
)

if not exist "%ROOT%\uranium.py" (
    echo.
    echo  [fout] Kon de repo-root niet vinden ^(uranium.py missing^).
    echo         Geef het pad als argument:  build.bat ^<repo-pad^>
    echo         voorbeeld:  build.bat C:\Users\jouw\Downloads\idk-okay
    echo.
    set /p "ROOT=Repo-pad: "
    if not exist "%ROOT%\uranium.py" (
        echo  [fout] Geen geldig repo-pad.
        pause
        exit /b 1
    )
)

REM --- Python controle ---
where python >nul 2>nul
if errorlevel 1 (
    echo  [fout] Python niet gevonden. Installeer Python 3.11+ van https://python.org
    echo         en vink "Add Python to PATH" aan.
    pause
    exit /b 1
)

echo.
echo  ÔÜø´©Å  Uranium — starten
echo  --------------------------------------------------
echo  Repo:  %ROOT%
echo.
echo  De app zet zichzelf op ^(venv + afhankelijkheden + Ollama^) en
echo  start dan de GUI. Eerste start kan even duren.
echo.

REM --- Start de app (bootstrap regelt de rest) ---
cd /d "%ROOT%"
python uranium.py

echo.
echo  (App eindigde — sluit het venster als je klaar bent.)
pause
