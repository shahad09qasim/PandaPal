@echo off
rem ---------------------------------------------------------------
rem  Builds dist\StudyCat.exe
rem  Double-click this file, or run it in a terminal.
rem  Needs Python 3 (the "py" launcher) and an internet connection
rem  the first time (to download pygame and PyInstaller).
rem ---------------------------------------------------------------
cd /d "%~dp0"

if not exist .venv (
    echo [1/4] Creating the virtual environment ...
    py -3 -m venv .venv || goto :error
) else (
    echo [1/4] Virtual environment already exists.
)

echo [2/4] Installing the packages ...
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -q -r requirements.txt -r requirements-build.txt || goto :error

echo [3/4] Running the tests ...
.venv\Scripts\python.exe -m unittest discover -s tests -t . || goto :error

echo [4/4] Building the .exe (this takes a minute) ...
rem --onefile   : everything inside ONE .exe file
rem --windowed  : no black console window
rem --add-data  : files the program needs (source;folder inside the .exe)
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name StudyCat --icon icon\studycat.ico ^
    --add-data "icon;icon" ^
    --add-data "art;art" ^
    --add-data "art_template;art_template" ^
    --add-data "catpal\assets;catpal\assets" ^
    --add-data "catpal\data;catpal\data" ^
    main.py || goto :error

echo.
echo Done!  Your program is here:  dist\StudyCat.exe
if not defined NOPAUSE pause
exit /b 0

:error
echo.
echo Something went wrong. Read the messages above.
if not defined NOPAUSE pause
exit /b 1
