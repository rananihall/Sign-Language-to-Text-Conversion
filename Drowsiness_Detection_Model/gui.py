import customtkinter as ctk
import tkinter.messagebox as messagebox
from tkinter import filedialog
from PIL import Image, ImageTk
import cv2
import threading
from drowsiness_detector import DrowsinessDetector
from utils import resize_image, save_output
import os

class DrowsinessDetectionApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Drowsiness & Alertness Monitor | Professional Edition")
        self.geometry("1100x750")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.detector = DrowsinessDetector()
        self.cap = None
        self.running = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header
        self.header = ctk.CTkFrame(self, fg_color="#1a1a2e", corner_radius=0, height=80)
        self.header.pack(side="top", fill="x")
        self.header.pack_propagate(False)
        
        ctk.CTkLabel(self.header, text="😴 Advanced Drowsiness & Alertness Monitor", font=("Segoe UI", 28, "bold"), text_color="#2ecc71").pack(pady=20)
        
        # Main Layout
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left Sidebar (Controls)
        self.ctrl_panel = ctk.CTkFrame(self.main_frame, width=300, corner_radius=15, fg_color="#16213e")
        self.ctrl_panel.pack(side="left", fill="y", padx=(0, 20))
        
        ctk.CTkLabel(self.ctrl_panel, text="Control Panel", font=("Segoe UI", 20, "bold"), text_color="#2ecc71").pack(pady=(20, 30))
        
        button_font = ("Segoe UI", 16, "bold")
        
        self.btn_img = ctk.CTkButton(self.ctrl_panel, text="📸 Upload Image", font=button_font, height=45, fg_color="#0f3460", hover_color="#2ecc71", command=self.process_image)
        self.btn_img.pack(pady=10, padx=20, fill="x")
        
        self.btn_vid = ctk.CTkButton(self.ctrl_panel, text="🎞️ Upload Video", font=button_font, height=45, fg_color="#0f3460", hover_color="#2ecc71", command=self.process_video)
        self.btn_vid.pack(pady=10, padx=20, fill="x")
        
        self.btn_web = ctk.CTkButton(self.ctrl_panel, text="🎥 Start Webcam", font=button_font, height=45, fg_color="#0f3460", hover_color="#2ecc71", command=self.start_webcam)
        self.btn_web.pack(pady=10, padx=20, fill="x")
        
        self.btn_stop = ctk.CTkButton(self.ctrl_panel, text="⏹️ Stop Stream", font=button_font, height=45, fg_color="#e74c3c", hover_color="#c0392b", command=self.stop_stream)
        self.btn_stop.pack(pady=10, padx=20, fill="x")
        
        # Stats Panel
        self.stats_frame = ctk.CTkFrame(self.ctrl_panel, fg_color="#1a1a2e", corner_radius=10)
        self.stats_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(self.stats_frame, text="Live Monitoring Stats", font=("Segoe UI", 16, "bold"), text_color="#2ecc71").pack(pady=(10, 5))
        self.stats_label = ctk.CTkLabel(self.stats_frame, text="Total: 0 | Sleeping: 0", font=("Segoe UI", 20, "bold"), text_color="#e74c3c")
        self.stats_label.pack(pady=(5, 10))
        
        # Right Area (Display)
        self.right_area = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.right_area.pack(side="right", fill="both", expand=True)
        
        # Single Display Panel
        self.display_panel = ctk.CTkFrame(self.right_area, corner_radius=15, fg_color="#16213e")
        self.display_panel.pack(side="top", fill="both", expand=True)
        
        self.image_label = ctk.CTkLabel(self.display_panel, text="Awaiting Input...", font=("Segoe UI", 18), text_color="gray")
        self.image_label.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Drowsiness Report
        self.report_frame = ctk.CTkFrame(self.right_area, height=150, corner_radius=15, fg_color="#1a1a2e")
        self.report_frame.pack(side="bottom", fill="x", pady=(20, 0))
        self.report_frame.pack_propagate(False)
        
        ctk.CTkLabel(self.report_frame, text="Drowsiness Report", font=("Segoe UI", 16, "bold"), text_color="#e74c3c").pack(pady=(10, 5))
        self.report_textbox = ctk.CTkTextbox(self.report_frame, font=("Segoe UI", 14), fg_color="#16213e", text_color="#fff")
        self.report_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def process_image(self):
        self.stop_stream()
        filepath = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if filepath:
            print(f"DEBUG: File Loaded -> {filepath}")
            frame = cv2.imread(filepath)
            if frame is None:
                messagebox.showerror("Error", "Could not load image.")
                return
            
            detections, total, sleeping = self.detector.detect(frame)
            processed = self.detector.draw_annotations(frame, detections)
            
            self.stats_label.configure(text=f"Total: {total} | Sleeping: {sleeping}")
            
            filename = os.path.basename(filepath)
            save_output(processed, "processed_" + filename)
            
            self.display_frame(processed)
            self.update_report()
            
            if sleeping > 0:
                messagebox.showwarning("Alert", f"Sleeping persons detected: {sleeping}")

    def process_video(self):
        self.stop_stream()
        filepath = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.avi *.mkv")])
        if filepath:
            print(f"DEBUG: Video Loaded -> {filepath}")
            self.cap = cv2.VideoCapture(filepath)
            self.running = True
            threading.Thread(target=self.video_loop, daemon=True).start()

    def start_webcam(self):
        self.stop_stream()
        print("DEBUG: Webcam Started")
        self.cap = cv2.VideoCapture(0)
        self.running = True
        threading.Thread(target=self.video_loop, daemon=True).start()

    def stop_stream(self):
        self.running = False
        if self.cap:
            self.cap.release()
        self.image_label.configure(image=None, text="Stream Stopped")
        self.stats_label.configure(text="Total: 0 | Sleeping: 0")

    def video_loop(self):
        while self.running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break
            
            detections, total, sleeping = self.detector.detect(frame)
            processed = self.detector.draw_annotations(frame, detections)
            
            self.after(0, self.stats_label.configure, {"text": f"Total: {total} | Sleeping: {sleeping}"})
            self.after(0, self.display_frame, processed)
            self.after(0, self.update_report)
            
        self.stop_stream()

    def display_frame(self, frame):
        frame = resize_image(frame, 800, 500)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(frame.shape[1], frame.shape[0]))
        self.image_label.configure(image=ctk_img, text="")
        self.image_label.image = ctk_img
        
    def update_report(self):
        report_list = self.detector.get_report()
        if report_list:
            text = "\n".join(report_list)
            self.report_textbox.delete("1.0", "end")
            self.report_textbox.insert("end", text)
            self.report_textbox.yview_moveto(1) # Scroll to bottom
