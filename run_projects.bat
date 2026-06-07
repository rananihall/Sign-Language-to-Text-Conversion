@echo off
color 0B
:menu
cls
echo ==================================================
echo         ML INTERNSHIP PROJECTS LAUNCHER
echo ==================================================
echo.
echo Please select a project to run:
echo.
echo 1. Animal Detection Model
echo 2. Drowsiness Detection Model
echo 3. Nationality Detection Model
echo 4. Sign Language Detection
echo 5. Car Colour Detection
echo 6. Exit
echo.
set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" (
    cd Animal_Detection_Model
    python main.py
    cd ..
    pause
    goto menu
)
if "%choice%"=="2" (
    cd Drowsiness_Detection_Model
    python main.py
    cd ..
    pause
    goto menu
)
if "%choice%"=="3" (
    cd Nationality_Detection_Model
    python main.py
    cd ..
    pause
    goto menu
)
if "%choice%"=="4" (
    cd Sign_Language_Detection
    python main.py
    cd ..
    pause
    goto menu
)
if "%choice%"=="5" (
    cd Car_Colour_Detection
    python main.py
    cd ..
    pause
    goto menu
)
if "%choice%"=="6" (
    exit
)

echo Invalid choice! Please try again.
pause
goto menu
