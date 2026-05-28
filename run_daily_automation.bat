@echo off
REM Daily Automation Batch File
REM Run this with Windows Task Scheduler at 9 AM daily

echo ========================================
echo Manim Video Generator - Daily Automation
echo ========================================
echo Starting at %date% %time%
echo.

REM Change to script directory
cd /d "%~dp0"

REM Run the Python automation script
python daily_generate_and_upload.py

REM Log the completion
echo.
echo ========================================
echo Completed at %date% %time%
echo ========================================

REM Keep window open if running manually (optional)
REM pause