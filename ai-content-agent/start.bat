@echo off
chcp 65001 >nul
echo 🚀 Starting AI Content Agent...
echo.

cd /d "%~dp0"

REM 创建虚拟环境（如果不存在）
if not exist "venv" (
    echo 🐍 Creating virtual environment...
    python -m venv venv
)

REM 激活虚拟环境
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

echo 📦 Installing Python dependencies...
pip install -r requirements.txt

echo 📦 Installing frontend dependencies...
cd frontend
call npm install
cd ..

echo.
echo ✅ Dependencies installed!
echo.
echo Starting services...
echo.
echo 📊 Backend API: http://localhost:8000
echo 🌐 Frontend: http://localhost:3000
echo.
echo Press Ctrl+C to stop all services
echo.

start "Backend" cmd /k "cd /d \"%~dp0\" & call venv\Scripts\activate.bat & python api.py"

timeout /t 3 /nobreak >nul

cd frontend
start "Frontend" cmd /k "npm run dev"
