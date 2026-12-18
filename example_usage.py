#!/usr/bin/env python3
"""
Example usage scripts for the Multi-Face Recognition Attendance System.
Run this after setting up to see various ways to use the system.
"""

from face_attendance_system import FaceAttendanceSystem
import cv2
import numpy as np


def example_basic_usage():
    """Basic example: Initialize and run webcam."""
    print("=" * 50)
    print("Example 1: Basic Webcam Usage")
    print("=" * 50)

    system = FaceAttendanceSystem()

    # List known faces
    print(f"Known faces: {system.list_known_faces()}")

    # Run webcam (press 'q' to quit)
    # system.run_webcam(camera_index=0)


def example_add_faces_programmatically():
    """Example: Add faces from image files."""
    print("=" * 50)
    print("Example 2: Adding Faces Programmatically")
    print("=" * 50)

    system = FaceAttendanceSystem()

    # Add a person with multiple images
    # system.add_person("Alice", ["alice1.jpg", "alice2.jpg", "alice3.jpg"])

    print("Use: system.add_person('Name', ['img1.jpg', 'img2.jpg'])")


def example_process_image():
    """Example: Process a single image file."""
    print("=" * 50)
    print("Example 3: Process Single Image")
    print("=" * 50)

    system = FaceAttendanceSystem()

    # Process an image and save result
    # results = system.process_image("group_photo.jpg", "result.jpg")

    # Print results
    # for (top, right, bottom, left), name, conf in results:
    #     print(f"  Found: {name} (confidence: {conf:.2f})")


def example_attendance_reports():
    """Example: Generate attendance reports."""
    print("=" * 50)
    print("Example 4: Attendance Reports")
    print("=" * 50)

    system = FaceAttendanceSystem()

    # Get all attendance
    df = system.get_attendance_report()
    print("All attendance:")
    print(df.to_string(index=False) if not df.empty else "  No records")

    # Get today's attendance
    from datetime import datetime
    today = datetime.now().strftime('%Y-%m-%d')
    df_today = system.get_attendance_report(date=today)
    print(f"\nToday's attendance ({today}):")
    print(df_today.to_string(index=False) if not df_today.empty else "  No records today")


def example_custom_settings():
    """Example: Custom recognition settings."""
    print("=" * 50)
    print("Example 5: Custom Settings")
    print("=" * 50)

    # Stricter recognition (lower tolerance = fewer false positives)
    system_strict = FaceAttendanceSystem(tolerance=0.45, model="hog")

    # More lenient (higher tolerance = better for varied conditions)
    system_lenient = FaceAttendanceSystem(tolerance=0.65, model="hog")

    # Use CNN model for better accuracy (requires GPU)
    # system_cnn = FaceAttendanceSystem(model="cnn")

    print("Created systems with different settings")
    print(f"  Strict: tolerance=0.45")
    print(f"  Lenient: tolerance=0.65")


def example_headless_processing():
    """Example: Process video file without GUI."""
    print("=" * 50)
    print("Example 6: Headless Video Processing")
    print("=" * 50)

    system = FaceAttendanceSystem()

    # Process video file frame by frame
    # cap = cv2.VideoCapture("lecture.mp4")
    # frame_count = 0
    #
    # while cap.isOpened():
    #     ret, frame = cap.read()
    #     if not ret:
    #         break
    #
    #     # Process every 5th frame for speed
    #     if frame_count % 5 == 0:
    #         results = system.recognize_faces(frame)
    #         for _, name, _ in results:
    #             if name != "Unknown":
    #                 system.mark_attendance(name)
    #
    #     frame_count += 1
    #
    # cap.release()
    # print(f"Processed {frame_count} frames")
    # print(f"Attendance marked for: {system.recognized_in_session}")


def example_integration():
    """Example: Integrate into another application."""
    print("=" * 50)
    print("Example 7: Integration Example")
    print("=" * 50)

    class MyApp:
        def __init__(self):
            self.attendance_system = FaceAttendanceSystem()
            self.last_recognized = set()

        def process_frame(self, frame):
            """Process a single frame from your camera feed."""
            results = self.attendance_system.recognize_faces(frame)

            # Draw on frame
            frame = self.attendance_system.draw_results(frame, results)

            # Handle new recognitions
            for _, name, confidence in results:
                if name != "Unknown" and name not in self.last_recognized:
                    self.last_recognized.add(name)
                    self.on_new_recognition(name, confidence)

            return frame

        def on_new_recognition(self, name, confidence):
            """Callback when new face recognized."""
            print(f"🎓 {name} recognized! (confidence: {confidence:.2f})")
            # Here you could: send notification, update database, etc.

        def get_today_attendance(self):
            """Get today's attendance list."""
            from datetime import datetime
            today = datetime.now().strftime('%Y-%m-%d')
            df = self.attendance_system.get_attendance_report(date=today)
            return df['name'].tolist() if not df.empty else []

    print("See MyApp class for integration pattern")


def main():
    print("\n🎓 Multi-Face Recognition Attendance System - Examples\n")

    examples = [
        ("Basic Usage", example_basic_usage),
        ("Add Faces", example_add_faces_programmatically),
        ("Process Image", example_process_image),
        ("Attendance Reports", example_attendance_reports),
        ("Custom Settings", example_custom_settings),
        ("Headless Video", example_headless_processing),
        ("Integration", example_integration),
    ]

    for name, func in examples:
        func()
        print()

    print("=" * 50)
    print("Run individual examples by uncommenting code")
    print("Start with: python gui_attendance.py")
    print("=" * 50)


if __name__ == "__main__":
    main()