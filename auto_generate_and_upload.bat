@echo off
REM ============================================
REM Manim Video Generator - Daily Automation
REM Generates videos and uploads to YouTube
REM ============================================

echo.
echo ========================================
echo Manim Video Generator - Daily Run
echo ========================================
echo.

REM Change to project directory
cd /d "c:\Users\nagan\OneDrive - Nanyang Technological University\Desktop\projects\manim-shorts-generator\manim-generator"

REM Activate virtual environment
call venv\Scripts\activate

REM Get current date/time for logging
set TIMESTAMP=%date:~-4%%date:~-7,2%%date:~-10,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set TIMESTAMP=%TIMESTAMP: =0%

echo [%time%] Starting daily video generation...
echo.

REM ============================================
REM Step 1: Generate Scripts
REM ============================================
echo [1/3] Generating video scripts...
echo.

python generate_supervised.py --count 5 --no-render

if errorlevel 1 (
    echo.
    echo ERROR: Script generation failed!
    pause
    exit /b 1
)

echo.
echo [%time%] Scripts generated successfully
echo.

REM ============================================
REM Step 2: Render Videos
REM ============================================
echo [2/3] Rendering videos...
echo.

python render_all.py

if errorlevel 1 (
    echo.
    echo ERROR: Video rendering failed!
    pause
    exit /b 1
)

echo.
echo [%time%] Videos rendered successfully
echo.

REM ============================================
REM Step 3: Upload to YouTube
REM ============================================
echo [3/3] Uploading to YouTube...
echo.

python upload_all_videos.py --privacy unlisted

if errorlevel 1 (
    echo.
    echo ERROR: Upload failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Daily run complete!
echo Time: %time%
echo ========================================
echo.

REM Save log
echo Daily run completed at %TIMESTAMP% >> logs\automation.log

pause
