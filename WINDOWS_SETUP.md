# Windows Setup Guide

This guide will help you set up the backend on Windows.

## Prerequisites

- **Python 3.9 or higher** - Download from [python.org](https://www.python.org/downloads/)
  - ✅ Check "Add Python to PATH" during installation
- **Git** (optional) - Download from [git-scm.com](https://git-scm.com/download/win)
- **PostgreSQL** (optional, for production) - Download from [postgresql.org](https://www.postgresql.org/download/windows/)

## Installation Steps

### 1. Open Command Prompt or PowerShell

Press `Win + R`, type `cmd` or `powershell`, and press Enter.

### 2. Navigate to Backend Directory

```cmd
cd path\to\project\backend
```

### 3. Create Virtual Environment

```cmd
python -m venv venv
```

### 4. Activate Virtual Environment

**In Command Prompt (cmd):**
```cmd
venv\Scripts\activate.bat
```

**In PowerShell:**
```powershell
venv\Scripts\Activate.ps1
```

If you get an execution policy error in PowerShell, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 5. Upgrade pip

```cmd
python -m pip install --upgrade pip
```

### 6. Install Dependencies

```cmd
pip install -r requirements.txt
```

**Note:** All packages use binary wheels, so no compilation is needed on Windows.

### 7. Create .env File

Create a `.env` file in the `backend` directory with:

```env
# Database Configuration (SQLite for simplicity)
DATABASE_URL=sqlite:///./nutrition.db

# JWT Configuration
SECRET_KEY=your-secret-key-change-this-in-production-min-32-chars-long-please
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**For PostgreSQL on Windows:**
```env
DATABASE_URL=postgresql://username:password@localhost:5432/nutrition_db
```

### 8. Run Database Migrations (if using PostgreSQL)

```cmd
alembic upgrade head
```

### 9. Start the Server

```cmd
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Troubleshooting

### Issue: "python is not recognized"
**Solution:** Add Python to PATH or use `py` instead of `python`:
```cmd
py -m venv venv
py -m pip install -r requirements.txt
```

### Issue: "pip is not recognized"
**Solution:** Use `python -m pip` instead:
```cmd
python -m pip install -r requirements.txt
```

### Issue: PowerShell execution policy error
**Solution:** Run PowerShell as Administrator and execute:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: Package installation fails
**Solution:** 
1. Make sure you're using the latest pip: `python -m pip install --upgrade pip`
2. All packages in `requirements.txt` use binary wheels, so compilation shouldn't be needed
3. If issues persist, try installing packages individually to identify the problematic one

### Issue: Port 8000 already in use
**Solution:** Use a different port:
```cmd
uvicorn main:app --reload --port 8001
```

## Optional: Install Image Recognition Dependencies

For advanced image recognition features:

```cmd
pip install opencv-python==4.10.0.84
pip install tensorflow==2.18.0
```

**Note:** TensorFlow 2.18.0 includes pre-built Windows wheels, so no compilation needed.

## Quick Start Script (Windows)

Create a file `start_backend.bat`:

```batch
@echo off
cd /d %~dp0
call venv\Scripts\activate.bat
uvicorn main:app --reload --host 0.0.0.0 --port 8000
pause
```

Double-click `start_backend.bat` to start the server.

## Next Steps

1. ✅ Backend is running
2. Set up the Flutter mobile app (see `mobile_app/README.md`)
3. Update API base URL in `mobile_app/lib/config/api_config.dart` to your computer's IP address

## Windows-Specific Notes

- ✅ All Python packages use binary wheels (no compilation needed)
- ✅ `psycopg2-binary` works on Windows without PostgreSQL development libraries
- ✅ SQLite is included with Python (no additional setup needed)
- ✅ Virtual environment activation uses `\` instead of `/` (handled automatically)

