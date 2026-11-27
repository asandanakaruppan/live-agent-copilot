@echo off
REM Windows launcher - requires Python 3.8+ (free: https://www.python.org/downloads/)
cd /d "%~dp0"
where py >nul 2>nul && (py -3 run.py %*) || (python run.py %*)
pause
