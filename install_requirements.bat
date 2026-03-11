@echo off
echo Hand Cricket Game - Requirements Installer
echo =======================================
echo.

REM Set Python 3.11 path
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

echo Found Python 3.11
echo.

REM Install required packages
echo Installing required packages...
%PIP_PATH% install opencv-python
%PIP_PATH% install mediapipe
%PIP_PATH% install numpy

echo.
echo Installation complete!
echo You can now run the game using run_game.bat
pause 