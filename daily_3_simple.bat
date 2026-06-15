@echo off
REM Daily 3-video automation (Simple wrapper)
REM Uses existing tested scripts

echo ========================================
echo Daily 3-Video Automation
echo ========================================
echo.

REM Activate venv
call venv\Scripts\activate.bat

REM Run automation
python daily_3_auto_simple.py

REM Deactivate
call venv\Scripts\deactivate.bat

echo.
echo ========================================
echo Complete!
echo ========================================
pause
