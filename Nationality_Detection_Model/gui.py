import customtkinter as ctk
from tkinter import filedialog
import tkinter.messagebox as messagebox
from PIL import Image, ImageTk
import cv2
from nationality_model import NationalityModel
from emotion_detector import EmotionDetector
from utils import resize_image, format_results

class NationalityDetectionApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Nationality & Demographics Analysis | Professional Edition")
        self.geometry("1100x750")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.emotion_detector = EmotionDetector()
        self.model = NationalityModel(self.emotion_detector)
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header
        self.header = ctk.CTkFrame(self, fg_color="#1a1a2e", corner_radius=0, height=80)
        self.header.pack(side="top", fill="x")
        self.header.pack_propagate(False)
        
        ctk.CTkLabel(self.header, text="🌍 Demographics & Nationality Intelligence", font=("Segoe UI", 28, "bold"), text_color="#9b59b6").pack(pady=20)
        
        # Main Layout
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left Panel (Display)
        self.left_panel = ctk.CTkFrame(self.main_frame, corner_radius=15, fg_color="#16213e")
        self.left_panel.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        self.image_label = ctk.CTkLabel(self.left_panel, text="Upload an Image to analyze", font=("Segoe UI", 18), text_color="gray")
        self.image_label.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Right Panel (Controls & Results)
        self.right_panel = ctk.CTkFrame(self.main_frame, width=350, corner_radius=15, fg_color="#16213e")
        self.right_panel.pack(side="right", fill="y")
        self.right_panel.pack_propagate(False)
        
        ctk.CTkLabel(self.right_panel, text="Intelligence Panel", font=("Segoe UI", 20, "bold"), text_color="#9b59b6").pack(pady=(20, 20))
        
        self.upload_btn = ctk.CTkButton(self.right_panel, text="📸 Upload Face Image", font=("Segoe UI", 16, "bold"), height=50, fg_color="#0f3460", hover_color="#9b59b6", command=self.upload_image)
        self.upload_btn.pack(pady=10, padx=20, fill="x")
        
        self.results_frame = ctk.CTkFrame(self.right_panel, fg_color="#1a1a2e", corner_radius=10)
        self.results_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(self.results_frame, text="Analysis Report", font=("Segoe UI", 18, "bold"), text_color="#9b59b6").pack(pady=(15, 10))
        
        self.results_textbox = ctk.CTkTextbox(self.results_frame, font=("Segoe UI", 16), fg_color="transparent", text_color="#ecf0f1", wrap="word")
        self.results_textbox.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.results_textbox.configure(state="disabled")

    def upload_image(self):
        filepath = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if filepath:
            print(f"DEBUG: File Loaded -> {filepath}")
            image = cv2.imread(filepath)
            if image is None:
                messagebox.showerror("Error", "Could not load image.")
                return
            
            print("DEBUG: Detection Started...")
            predictions = self.model.process_image(image)
            formatted_text = format_results(predictions)
            print("DEBUG: Detection Completed.")
            
            # Update UI
            self.results_textbox.configure(state="normal")
            self.results_textbox.delete("0.0", "end")
            self.results_textbox.insert("0.0", formatted_text)
            self.results_textbox.configure(state="disabled")
            
            # Show Image
            display_img = resize_image(image, 600, 600)
            display_img_rgb = cv2.cvtColor(display_img, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(display_img_rgb)
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(display_img.shape[1], display_img.shape[0]))
            
            self.image_label.configure(image=ctk_img, text="")
            self.image_label.image = ctk_img
