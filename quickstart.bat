@echo off
echo ================================================
echo   MANIM SHORTS GENERATOR - Quick Start
echo ================================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate
echo.

REM Check if dependencies are installed
python -c "import manim" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo.
)

REM Check for .env file
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and add your API keys.
    echo.
    pause
    exit /b 1
)

REM Main menu
:menu
cls
echo ================================================
echo   MANIM SHORTS GENERATOR - Quick Start
echo ================================================
echo.
echo What would you like to do?
echo.
echo 1. Test problem selection
echo 2. Test voice generation (requires API key)
echo 3. Test script generation
echo 4. Test YouTube authentication
echo 5. Dry run (full workflow, no rendering)
echo 6. Generate 1 test video
echo 7. Generate 10 videos (full batch)
echo 8. View logs
echo 9. Exit
echo.
set /p choice="Enter choice (1-9): "

if "%choice%"=="1" goto test_problems
if "%choice%"=="2" goto test_voice
if "%choice%"=="3" goto test_script
if "%choice%"=="4" goto test_youtube
if "%choice%"=="5" goto dry_run
if "%choice%"=="6" goto test_video
if "%choice%"=="7" goto full_batch
if "%choice%"=="8" goto view_logs
if "%choice%"=="9" goto end

echo Invalid choice. Please try again.
pause
goto menu

:test_problems
cls
echo Testing problem selection...
echo.
python src/problem_generator.py
echo.
pause
goto menu

:test_voice
cls
echo Testing voice generation...
echo.
python src/voice_generator.py
echo.
pause
goto menu

:test_script
cls
echo Testing script generation...
echo.
python src/script_builder.py
echo.
pause
goto menu

:test_youtube
cls
echo Testing YouTube authentication...
echo.
python src/youtube_uploader.py
echo.
pause
goto menu

:dry_run
cls
echo Running dry run (no rendering/uploading)...
echo.
python src/orchestrator.py --dry-run --test
echo.
pause
goto menu

:test_video
cls
echo Generating 1 test video...
echo This may take 5-10 minutes depending on your system.
echo.
set /p confirm="Continue? (y/n): "
if /i not "%confirm%"=="y" goto menu
echo.
python src/orchestrator.py --test
echo.
pause
goto menu

:full_batch
cls
echo Generating 10 videos (full batch)...
echo This will take 1-2 hours depending on your system.
echo.
set /p confirm="Continue? (y/n): "
if /i not "%confirm%"=="y" goto menu
echo.
python run_daily.py
echo.
pause
goto menu

:view_logs
cls
echo Recent log files:
echo.
dir /b /o-d logs\*.log 2>nul
dir /b /o-d logs\*.json 2>nul
echo.
set /p logfile="Enter log filename to view (or press Enter to go back): "
if "%logfile%"=="" goto menu
if exist "logs\%logfile%" (
    type "logs\%logfile%"
    echo.
) else (
    echo File not found: %logfile%
)
pause
goto menu

:end
echo.
echo Thank you for using Manim Shorts Generator!
echo.
deactivate
exit /b 0
