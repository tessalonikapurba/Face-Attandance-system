@echo off
:: ========================================================
:: Automatic Library Installer & Runner for main.py
:: ========================================================

:: Check if Python is installed
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo Python is not installed. Please install Python first.
    pause
    exit /b
)

:: List of required Python libraries
set LIBS=tkinter cv2 pillow deepface sqlite3

:: Create a temporary requirements file
echo Installing required Python libraries...
(
    echo opencv-python
    echo pillow
    echo deepface
) > requirements.txt

:: Install libraries
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

:: Check if installation was successful
IF %ERRORLEVEL% NEQ 0 (
    echo Failed to install required libraries.
    pause
    exit /b
)

:: Run the main application
echo Starting the application...
python main.py

pause