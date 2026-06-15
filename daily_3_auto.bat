@echo off
REM Daily automation: 3 problems → 3 videos → upload
REM Full AI pipeline - no database needed

echo ========================================
echo Daily Automation: 3 Videos/Day
echo ========================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run daily pipeline
python daily_3_auto.py --categories geometry algebra probability

REM Deactivate
deactivate

echo.
echo ========================================
echo Pipeline Complete!
echo ========================================
pause
