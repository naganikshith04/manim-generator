@echo off
REM ============================================
REM Daily Batch - Generate 5 Videos per Category
REM Total: 30 videos (6 categories x 5 videos)
REM ============================================

echo.
echo ========================================
echo Daily Batch Generation - All Categories
echo ========================================
echo.
echo This will generate:
echo   - 5 geometry videos
echo   - 5 algebra videos
echo   - 5 probability videos
echo   - 5 number theory videos
echo   - 5 logic puzzles videos
echo   - 5 combinatorics videos
echo.
echo Total: 30 videos
echo Estimated time: 30-45 minutes
echo.
echo ========================================
echo.

REM Change to project directory
cd /d "c:\Users\nagan\OneDrive - Nanyang Technological University\Desktop\projects\manim-shorts-generator\manim-generator"

REM Activate virtual environment (if using one)
REM call venv\Scripts\activate

REM Run the daily batch script
python daily_batch_all_categories.py

pause
