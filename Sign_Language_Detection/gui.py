import customtkinter as ctk
import tkinter.messagebox as messagebox
from tkinter import filedialog
from PIL import Image, ImageTk
import cv2
import threading
from gesture_detector import GestureDetector
from time_validator import is_system_available
from utils import resize_image
import os

class SignLanguageApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Sign Language Detection | Professional Edition")
        self.geometry("1100x800")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Check Time Constraint First
        available, msg = is_system_available()
        if not available:
            messagebox.showerror("Access Denied", msg)
            self.destroy()
            return
            
        print("DEBUG: Loading Mediapipe Hands...")
        self.detector = GestureDetector()
        self.cap = None
        self.running = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header
        self.header = ctk.CTkFrame(self, fg_color="#1a1a2e", corner_radius=0, height=80)
        self.header.pack(side="top", fill="x")
        self.header.pack_propagate(False)
        
        ctk.CTkLabel(self.header, text="🤟 Advanced Sign Language Translator (Dynamic Sequence)", font=("Segoe UI", 28, "bold"), text_color="#00D2FF").pack(pady=20)
        
        # Main Layout
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Left Sidebar (Controls)
        self.ctrl_panel = ctk.CTkFrame(self.main_frame, width=300, corner_radius=15, fg_color="#16213e")
        self.ctrl_panel.pack(side="left", fill="y", padx=(0, 20))
        
        ctk.CTkLabel(self.ctrl_panel, text="Control Panel", font=("Segoe UI", 20, "bold"), text_color="#00D2FF").pack(pady=(20, 30))
        
        button_font = ("Segoe UI", 16, "bold")
        
        self.btn_img = ctk.CTkButton(self.ctrl_panel, text="📸 Upload Image", font=button_font, height=45, fg_color="#0f3460", hover_color="#00D2FF", command=self.process_image)
        self.btn_img.pack(pady=10, padx=20, fill="x")
        
        self.btn_web = ctk.CTkButton(self.ctrl_panel, text="🎥 Start Webcam", font=button_font, height=45, fg_color="#0f3460", hover_color="#00D2FF", command=self.start_webcam)
        self.btn_web.pack(pady=10, padx=20, fill="x")
        
        self.btn_stop = ctk.CTkButton(self.ctrl_panel, text="⏹️ Stop Stream", font=button_font, height=45, fg_color="#E74C3C", hover_color="#C0392B", command=self.stop_stream)
        self.btn_stop.pack(pady=10, padx=20, fill="x")
        
        self.btn_clear = ctk.CTkButton(self.ctrl_panel, text="🗑️ Clear Sentence", font=button_font, height=45, fg_color="#F39C12", hover_color="#D35400", command=self.clear_sentence)
        self.btn_clear.pack(pady=10, padx=20, fill="x")
        
        self.btn_show_chart = ctk.CTkButton(self.ctrl_panel, text="🗺️ View ASL Chart", font=button_font, height=45, fg_color="#9B59B6", hover_color="#8E44AD", command=self.toggle_chart)
        self.btn_show_chart.pack(pady=10, padx=20, fill="x")
        

        
        # Stats Panel
        self.stats_frame = ctk.CTkFrame(self.ctrl_panel, fg_color="#1a1a2e", corner_radius=10)
        self.stats_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(self.stats_frame, text="Current Frame Sign", font=("Segoe UI", 16, "bold"), text_color="#00D2FF").pack(pady=(10, 5))
        self.pred_label = ctk.CTkLabel(self.stats_frame, text="None", font=("Segoe UI", 26, "bold"), text_color="#2ECC71")
        self.pred_label.pack(pady=(5, 10))
        
        # Right Area (Display & Sentence)
        self.right_area = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.right_area.pack(side="right", fill="both", expand=True)
        
        # Single Display Panel
        self.display_panel = ctk.CTkFrame(self.right_area, corner_radius=15, fg_color="#16213e")
        self.display_panel.pack(side="top", fill="both", expand=True)
        
        self.image_label = ctk.CTkLabel(self.display_panel, text="Awaiting Input...", font=("Segoe UI", 18), text_color="gray")
        self.image_label.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Sentence Dashboard
        self.sentence_frame = ctk.CTkFrame(self.right_area, height=160, corner_radius=15, fg_color="#1a1a2e")
        self.sentence_frame.pack(side="bottom", fill="x", pady=(20, 0))
        self.sentence_frame.pack_propagate(False)
        
        ctk.CTkLabel(self.sentence_frame, text="Constructed Sentence", font=("Segoe UI", 16, "bold"), text_color="#00D2FF").pack(pady=(15, 0))
        self.sentence_label = ctk.CTkLabel(self.sentence_frame, text="Awaiting gestures to translate...", font=("Segoe UI", 26, "bold"), text_color="gray", wraplength=700)
        self.sentence_label.pack(pady=25)

    def process_image(self):
        self.stop_stream()
        filepath = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if filepath:
            frame = cv2.imread(filepath)
            if frame is None:
                messagebox.showerror("Error", "Could not load image.")
                return
            
            processed, prediction, sentence = self.detector.predict_gesture(frame)
            
            self.pred_label.configure(text=f"{prediction}")
            display_text = sentence if sentence else "Awaiting gestures to translate..."
            text_color = "#fff" if sentence else "gray"
            self.sentence_label.configure(text=display_text, text_color=text_color)
            self.display_frame(processed)

    def start_webcam(self):
        self.stop_stream()
        self.detector.clear_sentence()
        self.sentence_label.configure(text="Awaiting gestures to translate...", text_color="gray")
        self.cap = cv2.VideoCapture(0)
        self.running = True
        threading.Thread(target=self.video_loop, daemon=True).start()

    def stop_stream(self):
        self.running = False
        if self.cap:
            self.cap.release()
        self.image_label.configure(image=None, text="Stream Stopped")
        self.pred_label.configure(text="None")
        
    def clear_sentence(self):
        self.detector.clear_sentence()
        self.sentence_label.configure(text="Awaiting gestures to translate...", text_color="gray")

    def video_loop(self):
        while self.running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break
            
            processed, prediction, sentence = self.detector.predict_gesture(frame)
            
            display_text = sentence if sentence else "Awaiting gestures to translate..."
            text_color = "#fff" if sentence else "gray"
            
            self.after(0, self.pred_label.configure, {"text": f"{prediction}"})
            self.after(0, self.sentence_label.configure, {"text": display_text, "text_color": text_color})
            self.after(0, self.display_frame, processed)
            
        self.stop_stream()

    def display_frame(self, frame):
        frame = resize_image(frame, 800, 500)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(frame.shape[1], frame.shape[0]))
        self.image_label.configure(image=ctk_img, text="")
        self.image_label.image = ctk_img

    def toggle_chart(self):
        # If the window is already open and exists, close it
        if hasattr(self, "chart_window") and self.chart_window and self.chart_window.winfo_exists():
            self.chart_window.destroy()
            self.chart_window = None
            return
            
        # Create a new top-level popup window
        self.chart_window = ctk.CTkToplevel(self)
        self.chart_window.title("ASL Fingerspelling Reference Guide")
        self.chart_window.geometry("700x650")
        self.chart_window.configure(fg_color="#1a1a2e")
        self.chart_window.transient(self) # Keep on top of main window
        
        try:
            chart_path = os.path.join(os.path.dirname(__file__), "asl_chart.png")
            pil_img = Image.open(chart_path)
            # Resize image to fit nicely inside the modal while maintaining a premium look
            pil_img = pil_img.resize((660, 520), Image.Resampling.LANCZOS)
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(660, 520))
            
            # Title
            title_lbl = ctk.CTkLabel(self.chart_window, text="📚 ASL Fingerspelling Reference Guide", font=("Segoe UI", 18, "bold"), text_color="#00D2FF")
            title_lbl.pack(pady=(15, 10))
            
            # Image label
            img_lbl = ctk.CTkLabel(self.chart_window, image=ctk_img, text="")
            img_lbl.image = ctk_img
            img_lbl.pack(padx=20, pady=10)
            
            # Close button
            close_btn = ctk.CTkButton(self.chart_window, text="❌ Close Reference", font=("Segoe UI", 14, "bold"), height=35, fg_color="#E74C3C", hover_color="#C0392B", command=self.chart_window.destroy)
            close_btn.pack(pady=(10, 15))
        except Exception as e:
            messagebox.showerror("Error", f"Could not load reference chart image: {e}")
            self.chart_window.destroy()
            self.chart_window = None
