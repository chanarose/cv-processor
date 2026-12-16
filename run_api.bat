@echo off
REM Run the CV Assistant API

echo Starting CV Assistant API...
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if ANTHROPIC_API_KEY is set
if "%ANTHROPIC_API_KEY%"=="" (
    echo Warning: ANTHROPIC_API_KEY environment variable not set
    echo Please set it before running the API:
    echo   set ANTHROPIC_API_KEY=sk-ant-...
    echo.
)

REM Install requirements if needed
echo Checking dependencies...
pip show flask >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing requirements...
    pip install -r requirements.txt
)

echo.
echo Starting Flask server...
echo.
cd src\api
python app.py
pause
