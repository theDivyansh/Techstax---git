@echo off
REM GitHub Webhook Integration Application - Windows Setup Script

echo.
echo 🚀 Setting up GitHub Webhook Integration Application...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✓ %PYTHON_VERSION% found

REM Create virtual environment
echo.
echo 📦 Creating virtual environment...
python -m venv venv

echo ✓ Virtual environment created

REM Install dependencies
echo.
echo 📥 Installing dependencies...
call venv\Scripts\pip install -r requirements.txt

echo ✓ Dependencies installed

REM Create .env file if it doesn't exist
if not exist .env (
    echo.
    echo 📝 Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please update .env with your MongoDB URI and other settings
)

echo.
echo ✅ Setup complete!
echo.
echo 📋 Next steps:
echo 1. Update .env with your MongoDB URI: notepad .env
echo 2. Start MongoDB: mongod
echo 3. Run the application: venv\Scripts\python run.py
echo.
echo 🌐 Application will be available at http://localhost:5000
echo.

pause
