@echo off
REM Windows Batch Script to Start Backend Server
REM Double-click this file to start the backend

echo ========================================
echo   Nutrition App - Backend Server
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo.
    echo Please create it first:
    echo   python -m venv venv
    echo   venv\Scripts\activate.bat
    echo   pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo [1/3] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment!
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist ".env" (
    echo [WARNING] .env file not found!
    echo.
    echo Creating default .env file...
    (
        echo DATABASE_URL=sqlite:///./nutrition.db
        echo SECRET_KEY=your-secret-key-change-this-in-production-min-32-chars-long-please
        echo ALGORITHM=HS256
        echo ACCESS_TOKEN_EXPIRE_MINUTES=30
    ) > .env
    echo [INFO] Default .env file created. Please update SECRET_KEY for production!
    echo.
)

REM Start the server
echo [2/3] Starting backend server...
echo.
echo ========================================
echo   Server starting on http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo ========================================
echo.
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause

