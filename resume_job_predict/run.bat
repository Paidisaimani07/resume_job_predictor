@echo off
REM Resume Job Predictor - Windows Startup Script

echo.
echo ╔════════════════════════════════════════╗
echo ║  Resume Job Predictor - Starting...   ║
echo ╚════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Check if requirements are installed
echo 📦 Checking dependencies...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Installing dependencies...
    pip install -r requirements.txt
)
echo ✅ Dependencies ready
echo.

REM Create uploads folder
if not exist uploads mkdir uploads
echo ✅ Uploads folder ready
echo.

REM Start the app
echo 🚀 Starting Resume Job Predictor...
echo.
echo 📍 The app will be available at: http://localhost:5000
echo 📍 Press Ctrl+C to stop the server
echo.

python app.py

pause
