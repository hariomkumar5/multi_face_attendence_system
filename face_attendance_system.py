#!/usr/bin/env python3
"""
Multi-Face Recognition Attendance System
A student project for real-time face recognition and attendance tracking.

Developed by Hariom Kumar

Features:
- Real-time multi-face detection and recognition
- Attendance logging with timestamps
- Known faces database management
- CSV export for attendance records
- Configurable recognition thresholds
"""

import cv2
import face_recognition
import numpy as np
import pandas as pd
import os
import pickle
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Dict, Optional
import argparse


class FaceAttendanceSystem:
    """Main class for multi-face recognition and attendance tracking."""

    def __init__(
        self,
        known_faces_dir: str = "known_faces",
        attendance_file: str = "attendance.csv",
        encoding_file: str = "face_encodings.pkl",
        tolerance: float = 0.6,
        model: str = "hog"  # "hog" for CPU, "cnn" for GPU
    ):
        self.known_faces_dir = Path(known_faces_dir)
        self.attendance_file = Path(attendance_file)
        self.encoding_file = Path(encoding_file)
        self.tolerance = tolerance
        self.model = model

        # Known faces data
        self.known_encodings: List[np.ndarray] = []
        self.known_names: List[str] = []

        # Attendance tracking
        self.attendance_log: List[Dict] = []
        self.recognized_in_session: set = set()  # Track who's been marked present this session

        # Create directories
        self.known_faces_dir.mkdir(exist_ok=True)

        # Load existing data
        self._load_encodings()
        self._load_attendance()

    def _load_encodings(self) -> None:
        """Load face encodings from pickle file or regenerate from images."""
        if self.encoding_file.exists():
            try:
                with open(self.encoding_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_encodings = data.get('encodings', [])
                    self.known_names = data.get('names', [])
                print(f"Loaded {len(self.known_encodings)} known face encodings")
            except Exception as e:
                print(f"Error loading encodings: {e}. Regenerating...")
                self._regenerate_encodings()
        else:
            self._regenerate_encodings()

    def _regenerate_encodings(self) -> None:
        """Generate face encodings from images in known_faces directory."""
        self.known_encodings = []
        self.known_names = []

        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}

        for person_dir in self.known_faces_dir.iterdir():
            if not person_dir.is_dir():
                continue

            person_name = person_dir.name
            encodings_for_person = []

            for img_path in person_dir.iterdir():
                if img_path.suffix.lower() not in image_extensions:
                    continue

                try:
                    image = face_recognition.load_image_file(str(img_path))
                    encodings = face_recognition.face_encodings(image)

                    if encodings:
                        encodings_for_person.append(encodings[0])
                        print(f"  Encoded: {person_name}/{img_path.name}")
                    else:
                        print(f"  No face found in: {img_path.name}")
                except Exception as e:
                    print(f"  Error processing {img_path.name}: {e}")

            if encodings_for_person:
                # Average encodings for better accuracy
                avg_encoding = np.mean(encodings_for_person, axis=0)
                self.known_encodings.append(avg_encoding)
                self.known_names.append(person_name)

        self._save_encodings()
        print(f"Generated encodings for {len(self.known_names)} people")

    def _save_encodings(self) -> None:
        """Save face encodings to pickle file."""
        data = {
            'encodings': self.known_encodings,
            'names': self.known_names
        }
        with open(self.encoding_file, 'wb') as f:
            pickle.dump(data, f)

    def _load_attendance(self) -> None:
        """Load existing attendance records."""
        if self.attendance_file.exists():
            try:
                df = pd.read_csv(self.attendance_file)
                self.attendance_log = df.to_dict('records')
            except Exception as e:
                print(f"Error loading attendance: {e}")
                self.attendance_log = []

    def _save_attendance(self) -> None:
        """Save attendance records to CSV."""
        df = pd.DataFrame(self.attendance_log)
        df.to_csv(self.attendance_file, index=False)

    def add_person(self, name: str, images: List[str]) -> bool:
        """Add a new person to the known faces database."""
        person_dir = self.known_faces_dir / name
        person_dir.mkdir(exist_ok=True)

        for i, img_path in enumerate(images):
            if not os.path.exists(img_path):
                print(f"Image not found: {img_path}")
                continue

            # Copy image to person directory
            ext = Path(img_path).suffix
            new_path = person_dir / f"{name}_{i}{ext}"
            import shutil
            shutil.copy2(img_path, new_path)

        # Regenerate encodings
        self._regenerate_encodings()
        return True

    def recognize_faces(self, frame: np.ndarray) -> List[Tuple[Tuple[int, int, int, int], str, float]]:
        """
        Recognize faces in a frame.
        Returns list of (top, right, bottom, left), name, confidence
        """
        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Find faces
        face_locations = face_recognition.face_locations(rgb_small_frame, model=self.model)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        results = []

        for face_encoding, face_location in zip(face_encodings, face_locations):
            # Scale back up face locations
            top, right, bottom, left = face_location
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            name = "Unknown"
            confidence = 0.0

            if self.known_encodings:
                # Compare with known faces
                face_distances = face_recognition.face_distance(self.known_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)
                min_distance = face_distances[best_match_index]

                if min_distance <= self.tolerance:
                    name = self.known_names[best_match_index]
                    confidence = 1 - min_distance

            results.append(((top, right, bottom, left), name, confidence))

        return results

    def mark_attendance(self, name: str) -> bool:
        """Mark attendance for a recognized person."""
        if name == "Unknown" or name in self.recognized_in_session:
            return False

        now = datetime.now()
        record = {
            'name': name,
            'date': now.strftime('%Y-%m-%d'),
            'time': now.strftime('%H:%M:%S'),
            'timestamp': now.isoformat()
        }

        self.attendance_log.append(record)
        self.recognized_in_session.add(name)
        self._save_attendance()
        print(f"Attendance marked: {name} at {record['time']}")
        return True

    def draw_results(self, frame: np.ndarray, results: List) -> np.ndarray:
        """Draw recognition results on frame."""
        for (top, right, bottom, left), name, confidence in results:
            # Draw rectangle around face
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            # Draw label
            label = f"{name} ({confidence:.2f})" if name != "Unknown" else "Unknown"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]

            # Background for label
            cv2.rectangle(
                frame,
                (left, top - label_size[1] - 10),
                (left + label_size[0] + 10, top),
                color,
                cv2.FILLED
            )

            # Label text
            cv2.putText(
                frame,
                label,
                (left + 5, top - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

        return frame

    def run_webcam(self, camera_index: int = 0, mark_attendance: bool = True) -> None:
        """Run real-time face recognition from webcam."""
        cap = cv2.VideoCapture(camera_index)

        if not cap.isOpened():
            print(f"Error: Could not open camera {camera_index}")
            return

        print("Starting webcam... Press 'q' to quit, 'r' to reset session attendance")

        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to capture frame")
                break

            # Recognize faces
            results = self.recognize_faces(frame)

            # Mark attendance
            if mark_attendance:
                for _, name, _ in results:
                    if name != "Unknown":
                        self.mark_attendance(name)

            # Draw results
            frame = self.draw_results(frame, results)

            # Add info overlay
            info_text = f"Known faces: {len(self.known_names)} | Session marked: {len(self.recognized_in_session)}"
            cv2.putText(frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.imshow('Multi-Face Attendance System', frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                self.recognized_in_session.clear()
                print("Session attendance reset")

        cap.release()
        cv2.destroyAllWindows()

    def process_image(self, image_path: str, output_path: Optional[str] = None) -> List:
        """Process a single image for face recognition."""
        frame = cv2.imread(image_path)
        if frame is None:
            print(f"Error: Could not load image {image_path}")
            return []

        results = self.recognize_faces(frame)
        frame = self.draw_results(frame, results)

        if output_path:
            cv2.imwrite(output_path, frame)
            print(f"Result saved to {output_path}")

        return results

    def get_attendance_report(self, date: Optional[str] = None) -> pd.DataFrame:
        """Get attendance report, optionally filtered by date."""
        df = pd.DataFrame(self.attendance_log)
        if df.empty:
            return df

        if date:
            df = df[df['date'] == date]

        return df.sort_values('timestamp', ascending=False)

    def list_known_faces(self) -> List[str]:
        """List all known faces in the database."""
        return self.known_names.copy()


def main():
    parser = argparse.ArgumentParser(description="Multi-Face Recognition Attendance System")
    parser.add_argument('--mode', choices=['webcam', 'image', 'add', 'report', 'list'],
                        default='webcam', help='Operation mode')
    parser.add_argument('--camera', type=int, default=0, help='Camera index for webcam mode')
    parser.add_argument('--image', type=str, help='Image path for image mode')
    parser.add_argument('--output', type=str, help='Output image path for image mode')
    parser.add_argument('--name', type=str, help='Person name for add mode')
    parser.add_argument('--images', nargs='+', help='Image paths for add mode')
    parser.add_argument('--date', type=str, help='Date filter for report (YYYY-MM-DD)')
    parser.add_argument('--known-dir', type=str, default='known_faces', help='Known faces directory')
    parser.add_argument('--attendance-file', type=str, default='attendance.csv', help='Attendance CSV file')
    parser.add_argument('--tolerance', type=float, default=0.6, help='Recognition tolerance (0-1)')
    parser.add_argument('--model', choices=['hog', 'cnn'], default='hog', help='Face detection model')
    parser.add_argument('--no-attendance', action='store_true', help='Disable attendance marking')

    args = parser.parse_args()

    # Initialize system
    system = FaceAttendanceSystem(
        known_faces_dir=args.known_dir,
        attendance_file=args.attendance_file,
        tolerance=args.tolerance,
        model=args.model
    )

    if args.mode == 'webcam':
        system.run_webcam(camera_index=args.camera, mark_attendance=not args.no_attendance)

    elif args.mode == 'image':
        if not args.image:
            print("Error: --image required for image mode")
            return
        results = system.process_image(args.image, args.output)
        for _, name, conf in results:
            print(f"  {name}: {conf:.2f}")

    elif args.mode == 'add':
        if not args.name or not args.images:
            print("Error: --name and --images required for add mode")
            return
        system.add_person(args.name, args.images)

    elif args.mode == 'report':
        df = system.get_attendance_report(args.date)
        if df.empty:
            print("No attendance records found")
        else:
            print(df.to_string(index=False))

    elif args.mode == 'list':
        faces = system.list_known_faces()
        if faces:
            print("Known faces:")
            for name in faces:
                print(f"  - {name}")
        else:
            print("No known faces in database")


if __name__ == "__main__":
    main()