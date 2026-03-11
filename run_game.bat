@echo off
echo Hand Cricket Game Launcher
echo =======================
echo.

REM Use Python 3.11 specifically
set PYTHON_PATH="C:\Program Files\Python311\python.exe"
set PIP_PATH="C:\Program Files\Python311\Scripts\pip.exe"

REM Check if Python 3.11 is installed
%PYTHON_PATH% --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python 3.11 not found at %PYTHON_PATH%
    echo Please make sure Python 3.11 is installed at this location.
    pause
    exit /b 1
)

REM Check if required packages are installed
echo Checking required packages...
%PIP_PATH% show opencv-python >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing OpenCV...
    %PIP_PATH% install opencv-python
)

%PIP_PATH% show mediapipe >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing MediaPipe...
    %PIP_PATH% install mediapipe
)

%PIP_PATH% show numpy >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing NumPy...
    %PIP_PATH% install numpy
)

REM Download images if they don't exist
if not exist images\cricket_bat.png (
    echo Downloading images...
    %PYTHON_PATH% download_images.py
)

echo.
echo Choose a game version:
echo 1. Basic Hand Cricket Game
echo 2. Advanced Hand Cricket Game (with better UI)
echo.

set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" (
    echo Starting Basic Hand Cricket Game...
    %PYTHON_PATH% hand_cricket_game.py
) else if "%choice%"=="2" (
    echo Starting Advanced Hand Cricket Game...
    %PYTHON_PATH% hand_cricket_advanced.py
) else (
    echo Invalid choice. Please enter 1 or 2.
    pause
    exit /b 1
)

pause 