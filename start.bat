@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo  BlogFanout - one-click demo
echo ============================================================

where python >nul 2>nul
if errorlevel 1 (
    echo Python is not installed or not on PATH.
    echo Install Python 3.10+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist .venv (
    echo Creating virtual environment in .venv ...
    python -m venv .venv
    if errorlevel 1 ( pause & exit /b 1 )
)

call ".venv\Scripts\activate.bat"

echo.
echo Installing dependencies ...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt

echo.
echo Generating mock blog posts ...
python scripts\seed_posts.py

echo.
echo ============================================================
echo  Running BlogFanout (3 posts x 4 channels = 12 variants)
echo ============================================================
python scripts\run_fanout.py

echo.
echo ============================================================
echo  Done. Review queue in data\output\
echo ============================================================
pause
