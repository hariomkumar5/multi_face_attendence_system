# Multi-Face Recognition Attendance System

A Python-based student project for real-time multi-face recognition and automated attendance tracking using computer vision.

## Features

- 🎯 **Real-time multi-face detection** - Detect and recognize multiple faces simultaneously
- 📷 **Webcam support** - Live camera feed with face recognition overlay
- 🖥️ **GUI Interface** - Easy-to-use tkinter desktop application
- 📊 **Attendance tracking** - Automatic logging with timestamps
- 📁 **Face database management** - Add/remove known faces through GUI or CLI
- 📈 **CSV export** - Export attendance records for reports
- ⚙️ **Configurable** - Adjustable recognition tolerance and detection models

## Quick Start

### Option 1: Using Conda (Recommended for macOS)

The easiest way to get all dependencies working on macOS:

```bash
# Install miniforge if not already installed
# https://github.com/conda-forge/miniforge

# Create environment (one-time setup)
conda create -n face-attendance python=3.10 -y
conda activate face-attendance
conda install -c conda-forge dlib face_recognition opencv pandas pillow -y

# Then run the system
cd multi_face_rec_system
./run.sh gui
```

### Option 2: Using the provided setup script

```bash
# Run the setup script (recommended)
python setup.py

# Or manually install
pip install -r requirements.txt
```

**Note for macOS users:** You may need to install cmake first:
```bash
brew install cmake
```

**Note for Linux users:**
```bash
sudo apt-get update && sudo apt-get install python3-dev cmake
```

### 2. Add Known Faces

**Option A: Using the GUI (easiest)**
```bash
python gui_attendance.py
```
- Click "Select Images" to choose photos of a person
- Enter their name
- Click "Add Person"

**Option B: Using CLI**
```bash
# Add a person with multiple images
python face_attendance_system.py --mode add --name "John Doe" --images photo1.jpg photo2.jpg photo3.jpg

# Or organize images in folders:
# known_faces/
#   ├── John Doe/
#   │   ├── john1.jpg
#   │   └── john2.jpg
#   └── Jane Smith/
#       ├── jane1.jpg
#       └── jane2.jpg
```

### 3. Start Attendance Tracking

**GUI Mode (recommended):**
```bash
python gui_attendance.py
```
1. Enter camera index (usually 0 for built-in webcam)
2. Click "Start Camera"
3. Faces will be recognized and attendance marked automatically

**CLI Mode:**
```bash
# Webcam mode
python face_attendance_system.py --mode webcam --camera 0

# Process a single image
python face_attendance_system.py --mode image --image group_photo.jpg --output result.jpg

# View attendance report
python face_attendance_system.py --mode report

# List known faces
python face_attendance_system.py --mode list
```

## Project Structure

```
multi_face_rec_system/
├── face_attendance_system.py   # Core logic (CLI & library)
├── gui_attendance.py           # Tkinter GUI application
├── setup.py                    # Installation script
├── requirements.txt            # Python dependencies
├── known_faces/                # Known faces database (auto-created)
│   ├── Person Name/
│   │   ├── photo1.jpg
│   │   └── photo2.jpg
├── attendance.csv              # Attendance records (auto-created)
├── face_encodings.pkl          # Cached face encodings (auto-created)
└── sample_images/              # Place your test images here
```

## Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `--tolerance` | Recognition threshold (0.3-0.8, lower = stricter) | 0.6 |
| `--model` | Face detection model: `hog` (CPU) or `cnn` (GPU) | hog |
| `--camera` | Camera index for webcam | 0 |
| `--known-dir` | Directory for known faces | known_faces |
| `--attendance-file` | CSV file for attendance | attendance.csv |

## How It Works

1. **Face Detection**: Uses `face_recognition` library (based on dlib) to locate faces
2. **Face Encoding**: Converts each face to a 128-dimensional vector representation
3. **Face Recognition**: Compares detected face encodings with known faces using Euclidean distance
4. **Attendance Logging**: Records recognized faces with date/time to CSV

## Tips for Best Results

### Taking Good Reference Photos
- Use **clear, well-lit** photos
- **Frontal faces** work best
- **Multiple photos** per person (3-5) improve accuracy
- Avoid sunglasses, hats, or masks

### Camera Setup
- Good lighting is crucial
- Position camera at eye level
- Avoid backlighting

### Tuning Recognition
- **Lower tolerance** (0.4-0.5): Stricter, fewer false positives
- **Higher tolerance** (0.6-0.7): More lenient, better for varied lighting
- **HOG model**: Faster, works on CPU
- **CNN model**: More accurate, requires GPU

## Attendance Report

The system generates `attendance.csv` with columns:
- `name`: Person's name
- `date`: Date (YYYY-MM-DD)
- `time`: Time (HH:MM:SS)
- `timestamp`: Full ISO timestamp

View reports:
```bash
# All records
python face_attendance_system.py --mode report

# Specific date
python face_attendance_system.py --mode report --date 2024-01-15
```

## Troubleshooting

### "No module named 'face_recognition'"
```bash
pip install cmake dlib face_recognition
# On macOS: brew install cmake
# On Ubuntu: sudo apt-get install cmake libopenblas-dev liblapack-dev
```

### Camera not working
- Check camera index: `python -c "import cv2; print([i for i in range(5) if cv2.VideoCapture(i).isOpened()])")`
- Ensure no other app is using the camera
- Try `--camera 1` or `--camera 2`

### Slow performance
- Use `--model hog` (default) for CPU
- Reduce camera resolution in code
- Ensure good lighting

### Poor recognition accuracy
- Add more reference photos per person
- Adjust `--tolerance` (try 0.5 or 0.55)
- Ensure reference photos match camera conditions

## Requirements

- Python 3.8+
- OpenCV (cv2)
- face_recognition (dlib-based)
- NumPy, Pandas, Pillow
- tkinter (usually included with Python)

## License

MIT License - Feel free to use for educational purposes.

## Contributing

This is a student project. Improvements welcome:
- Add database support (SQLite/PostgreSQL)
- Implement face anti-spoofing
- Add email notifications
- Create web dashboard
- Add QR code backup check-in

## Acknowledgments

- [face_recognition](https://github.com/ageitgey/face_recognition) by Adam Geitgey
- [dlib](http://dlib.net/) by Davis King
- [OpenCV](https://opencv.org/) community