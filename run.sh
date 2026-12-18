#!/bin/bash
# Run script for Multi-Face Recognition Attendance System
# Automatically finds conda python or uses system python
# Developed by Hariom Kumar

# Try to find conda python
CONDA_PYTHON=""

# Check common conda locations
for path in \
    "/usr/local/Caskroom/miniforge/base/bin/python" \
    "/opt/miniforge3/bin/python" \
    "/opt/miniconda3/bin/python" \
    "$HOME/miniforge3/bin/python" \
    "$HOME/miniconda3/bin/python" \
    "$(which conda 2>/dev/null | sed 's|/conda$|/python|')"; do
    if [ -f "$path" ]; then
        CONDA_PYTHON="$path"
        break
    fi
done

# Fallback to system python3
if [ -z "$CONDA_PYTHON" ]; then
    CONDA_PYTHON="$(which python3)"
    echo "Using system Python: $CONDA_PYTHON"
else
    echo "Using conda Python: $CONDA_PYTHON"
fi

if [ ! -f "$CONDA_PYTHON" ]; then
    echo "Error: No Python interpreter found"
    exit 1
fi

# Check if running in GUI mode or CLI
if [ "$1" == "gui" ] || [ "$#" -eq 0 ]; then
    echo "Starting GUI..."
    $CONDA_PYTHON gui_attendance.py
elif [ "$1" == "webcam" ]; then
    shift
    $CONDA_PYTHON face_attendance_system.py --mode webcam "$@"
elif [ "$1" == "image" ]; then
    shift
    $CONDA_PYTHON face_attendance_system.py --mode image "$@"
elif [ "$1" == "add" ]; then
    shift
    $CONDA_PYTHON face_attendance_system.py --mode add "$@"
elif [ "$1" == "report" ]; then
    shift
    $CONDA_PYTHON face_attendance_system.py --mode report "$@"
elif [ "$1" == "list" ]; then
    $CONDA_PYTHON face_attendance_system.py --mode list
else
    echo "Usage: ./run.sh [gui|webcam|image|add|report|list] [options]"
    echo ""
    echo "Examples:"
    echo "  ./run.sh gui                    # Start GUI application"
    echo "  ./run.sh webcam --camera 0      # Start webcam mode"
    echo "  ./run.sh add --name John --images photo1.jpg photo2.jpg"
    echo "  ./run.sh report --date 2024-01-15"
    echo "  ./run.sh list"
fi