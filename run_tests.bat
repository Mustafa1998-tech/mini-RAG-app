@echo off
setlocal enabledelayedexpansion

echo Setting up Python environment...
call .\venv\Scripts\activate

:: Install dependencies
echo Installing dependencies...
pip install -e .
pip install pytest pytest-cov

:: Run tests
echo Running tests...
python -m pytest tests/ -v

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo =======================================
    echo Tests failed with error code %ERRORLEVEL%
    echo =======================================
    exit /b %ERRORLEVEL%
)

pause
