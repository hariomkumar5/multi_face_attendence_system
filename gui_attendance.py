#!/usr/bin/env python3
"""
GUI for Multi-Face Recognition Attendance System
Simple tkinter interface for the attendance system.

Developed by Hariom Kumar
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import threading
import os
from PIL import Image, ImageTk
from face_attendance_system import FaceAttendanceSystem


class AttendanceGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Multi-Face Attendance System")
        self.root.geometry("1000x700")

        # System instance
        self.system = FaceAttendanceSystem()
        self.camera_thread = None
        self.is_running = False
        self.cap = None

        self._setup_ui()
        self._refresh_known_faces()

    def _setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # Title
        title_label = ttk.Label(main_frame, text="Multi-Face Recognition Attendance System",
                                font=('Helvetica', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Left panel - Controls
        control_frame = ttk.LabelFrame(main_frame, text="Controls", padding="10")
        control_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))

        # Camera controls
        ttk.Label(control_frame, text="Camera Index:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.camera_var = tk.StringVar(value="0")
        ttk.Entry(control_frame, textvariable=self.camera_var, width=10).grid(row=0, column=1, pady=5)

        self.start_btn = ttk.Button(control_frame, text="Start Camera", command=self._start_camera)
        self.start_btn.grid(row=1, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))

        self.stop_btn = ttk.Button(control_frame, text="Stop Camera", command=self._stop_camera, state=tk.DISABLED)
        self.stop_btn.grid(row=2, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))

        ttk.Separator(control_frame, orient='horizontal').grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        # Add person section
        ttk.Label(control_frame, text="Add New Person", font=('Helvetica', 10, 'bold')).grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=5)

        ttk.Label(control_frame, text="Name:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(control_frame, textvariable=self.name_var, width=20).grid(row=5, column=1, pady=5)

        ttk.Button(control_frame, text="Select Images", command=self._select_images).grid(row=6, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        self.selected_images_label = ttk.Label(control_frame, text="No images selected")
        self.selected_images_label.grid(row=7, column=0, columnspan=2, sticky=tk.W)

        ttk.Button(control_frame, text="Add Person", command=self._add_person).grid(row=8, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))

        ttk.Separator(control_frame, orient='horizontal').grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        # Settings
        ttk.Label(control_frame, text="Settings", font=('Helvetica', 10, 'bold')).grid(row=10, column=0, columnspan=2, sticky=tk.W, pady=5)

        ttk.Label(control_frame, text="Tolerance:").grid(row=11, column=0, sticky=tk.W, pady=5)
        self.tolerance_var = tk.DoubleVar(value=0.6)
        ttk.Scale(control_frame, from_=0.3, to=0.8, variable=self.tolerance_var, orient=tk.HORIZONTAL).grid(row=11, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(control_frame, text="Model:").grid(row=12, column=0, sticky=tk.W, pady=5)
        self.model_var = tk.StringVar(value="hog")
        ttk.Combobox(control_frame, textvariable=self.model_var, values=["hog", "cnn"], width=17).grid(row=12, column=1, pady=5)

        ttk.Button(control_frame, text="Apply Settings", command=self._apply_settings).grid(row=13, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))

        # Middle panel - Video feed
        video_frame = ttk.LabelFrame(main_frame, text="Camera Feed", padding="10")
        video_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        video_frame.columnconfigure(0, weight=1)
        video_frame.rowconfigure(0, weight=1)

        self.video_label = ttk.Label(video_frame, text="Camera not started")
        self.video_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Right panel - Known faces & Attendance
        right_frame = ttk.Frame(main_frame)
        right_frame.grid(row=1, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0))
        right_frame.columnconfigure(0, weight=1)

        # Known faces list
        faces_frame = ttk.LabelFrame(right_frame, text="Known Faces", padding="10")
        faces_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        faces_frame.columnconfigure(0, weight=1)
        faces_frame.rowconfigure(0, weight=1)

        self.faces_listbox = tk.Listbox(faces_frame, height=10)
        self.faces_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        faces_scroll = ttk.Scrollbar(faces_frame, orient=tk.VERTICAL, command=self.faces_listbox.yview)
        faces_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.faces_listbox.configure(yscrollcommand=faces_scroll.set)

        ttk.Button(faces_frame, text="Refresh", command=self._refresh_known_faces).grid(row=1, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(faces_frame, text="Remove Selected", command=self._remove_person).grid(row=2, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))

        # Attendance log
        attendance_frame = ttk.LabelFrame(right_frame, text="Session Attendance", padding="10")
        attendance_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        attendance_frame.columnconfigure(0, weight=1)
        attendance_frame.rowconfigure(0, weight=1)

        columns = ('Name', 'Date', 'Time')
        self.attendance_tree = ttk.Treeview(attendance_frame, columns=columns, show='headings', height=10)
        for col in columns:
            self.attendance_tree.heading(col, text=col)
            self.attendance_tree.column(col, width=100)
        self.attendance_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        att_scroll = ttk.Scrollbar(attendance_frame, orient=tk.VERTICAL, command=self.attendance_tree.yview)
        att_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.attendance_tree.configure(yscrollcommand=att_scroll.set)

        ttk.Button(attendance_frame, text="Export CSV", command=self._export_attendance).grid(row=1, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(attendance_frame, text="Clear Session", command=self._clear_session).grid(row=2, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E))

        # Store selected images
        self.selected_images = []

    def _refresh_known_faces(self):
        self.faces_listbox.delete(0, tk.END)
        faces = self.system.list_known_faces()
        for face in faces:
            self.faces_listbox.insert(tk.END, face)
        self.status_var.set(f"Loaded {len(faces)} known faces")

    def _select_images(self):
        files = filedialog.askopenfilenames(
            title="Select face images",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        if files:
            self.selected_images = list(files)
            self.selected_images_label.config(text=f"{len(files)} image(s) selected")

    def _add_person(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a name")
            return
        if not self.selected_images:
            messagebox.showerror("Error", "Please select at least one image")
            return

        try:
            self.system.add_person(name, self.selected_images)
            self.name_var.set("")
            self.selected_images = []
            self.selected_images_label.config(text="No images selected")
            self._refresh_known_faces()
            messagebox.showinfo("Success", f"Added {name} to known faces")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add person: {e}")

    def _remove_person(self):
        selection = self.faces_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a person to remove")
            return

        name = self.faces_listbox.get(selection[0])
        if messagebox.askyesno("Confirm", f"Remove {name} from known faces?"):
            try:
                # Remove directory
                import shutil
                person_dir = self.system.known_faces_dir / name
                if person_dir.exists():
                    shutil.rmtree(person_dir)

                # Regenerate encodings
                self.system._regenerate_encodings()
                self._refresh_known_faces()
                messagebox.showinfo("Success", f"Removed {name}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to remove: {e}")

    def _apply_settings(self):
        self.system.tolerance = self.tolerance_var.get()
        self.system.model = self.model_var.get()
        self.system._regenerate_encodings()
        self.status_var.set(f"Settings applied: tolerance={self.tolerance_var.get()}, model={self.model_var.get()}")

    def _start_camera(self):
        try:
            camera_idx = int(self.camera_var.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid camera index")
            return

        self.cap = cv2.VideoCapture(camera_idx)
        if not self.cap.isOpened():
            messagebox.showerror("Error", f"Could not open camera {camera_idx}")
            return

        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_var.set("Camera running...")

        self.camera_thread = threading.Thread(target=self._camera_loop, daemon=True)
        self.camera_thread.start()

    def _stop_camera(self):
        self.is_running = False
        if self.cap:
            self.cap.release()
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.video_label.config(image='', text="Camera stopped")
        self.status_var.set("Camera stopped")

    def _camera_loop(self):
        while self.is_running and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break

            # Recognize faces
            results = self.system.recognize_faces(frame)

            # Mark attendance
            for _, name, _ in results:
                if name != "Unknown":
                    self.system.mark_attendance(name)

            # Draw results
            frame = self.system.draw_results(frame, results)

            # Convert to RGB for PIL
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Resize for display
            h, w = frame_rgb.shape[:2]
            max_w, max_h = 640, 480
            scale = min(max_w/w, max_h/h)
            new_w, new_h = int(w*scale), int(h*scale)
            frame_resized = cv2.resize(frame_rgb, (new_w, new_h))

            # Convert to PhotoImage
            img = Image.fromarray(frame_resized)
            imgtk = ImageTk.PhotoImage(image=img)

            # Update GUI (thread-safe)
            self.root.after(0, lambda: self._update_video(imgtk))

            # Update attendance tree
            self.root.after(0, self._update_attendance_tree)

        self.root.after(0, self._stop_camera)

    def _update_video(self, imgtk):
        self.video_label.config(image=imgtk, text="")
        self.video_label.image = imgtk  # Keep reference

    def _update_attendance_tree(self):
        # Clear and repopulate
        for item in self.attendance_tree.get_children():
            self.attendance_tree.delete(item)

        for record in self.system.attendance_log:
            if record['name'] in self.system.recognized_in_session:
                self.attendance_tree.insert('', 'end', values=(
                    record['name'], record['date'], record['time']
                ))

    def _export_attendance(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Export Attendance"
        )
        if filepath:
            df = self.system.get_attendance_report()
            df.to_csv(filepath, index=False)
            messagebox.showinfo("Success", f"Attendance exported to {filepath}")

    def _clear_session(self):
        self.system.recognized_in_session.clear()
        self._update_attendance_tree()
        self.status_var.set("Session attendance cleared")


def main():
    root = tk.Tk()
    app = AttendanceGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()