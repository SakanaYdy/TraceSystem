@echo off
cd /d "%~dp0"
echo Starting TraceSystem Server on port 8080...
echo Please open http://localhost:8080/frontend/ in your browser after startup.
python -m uvicorn server.main:app --host 0.0.0.0 --port 8080 --reload
pause