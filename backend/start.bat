@echo off
echo Starting AI Interview Backend...
cd /d "%~dp0"
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
pause
