@echo off
cd /d "%~dp0"
echo Starting Hand Gesture Control...

REM Check if venv exists, if so, we will try to fix it
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Installing/Verifying dependencies...
REM Force installing specific versions known to work together
venv\Scripts\python -m pip install "mediapipe==0.10.9" "protobuf<4" "numpy<2" opencv-python pyautogui --force-reinstall

echo Running script...
venv\Scripts\python hand_detection.py
pause
