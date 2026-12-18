@echo off
REM Run script for Multi-Face Recognition Attendance System (Windows)
REM Developed by Hariom Kumar

REM Check if running in GUI mode or CLI
if "%1"=="" (
    echo Starting GUI...
    python gui_attendance.py
    goto :eof
)

if "%1"=="gui" (
    echo Starting GUI...
    python gui_attendance.py
    goto :eof
)

if "%1"=="webcam" (
    shift
    python face_attendance_system.py --mode webcam %*
    goto :eof
)

if "%1"=="image" (
    shift
    python face_attendance_system.py --mode image %*
    goto :eof
)

if "%1"=="add" (
    shift
    python face_attendance_system.py --mode add %*
    goto :eof
)

if "%1"=="report" (
    shift
    python face_attendance_system.py --mode report %*
    goto :eof
)

if "%1"=="list" (
    python face_attendance_system.py --mode list
    goto :eof
)

echo Usage: run.bat [gui^|webcam^|image^|add^|report^|list] [options]
echo.
echo Examples:
echo   run.bat gui                    # Start GUI application
echo   run.bat webcam --camera 0      # Start webcam mode
echo   run.bat add --name John --images photo1.jpg photo2.jpg
echo   run.bat report --date 2024-01-15
echo   run.bat list