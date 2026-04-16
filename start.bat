@echo off
echo =======================================
echo     Starting Autonomous Job Finder
echo =======================================
echo.

echo Starting backend (FastAPI + Ollama Crawler)...
start "Job Finder Backend API" cmd /k "cd backend && venv\Scripts\activate.bat && uvicorn main:app --port 8000"

echo Starting frontend (Vite React UI)...
start "Job Finder Frontend UI" cmd /k "cd frontend && npm run dev"

echo.
echo Both servers have been launched in separate terminal windows.
echo Once they finish starting up, open your browser to:
echo http://localhost:5173/
echo.
echo Press any key to exit this launcher...
pause >nul
