# 🎓 AI & Machine Learning Portfolio: Sign Language & Computer Vision Suite

Welcome to my comprehensive AI & Machine Learning Portfolio! This repository contains my primary **Sign Language to Text Conversion** training project along with **5 advanced internship projects** covering computer vision, facial analysis, safety monitoring, and classification tasks.

All projects are consolidated here to provide a unified, reproducible, and professional suite of Machine Learning and Computer Vision applications.

---

## 🚀 Projects Overview & Directory Structure

This repository is organized as follows:

- **Root Level (`/`)**: Main Sign Language to Text Conversion Web Application (Flask, TensorFlow, OpenCV, MediaPipe, Docker).
- **`Animal_Detection_Model/`**: AI-powered classification of carnivorous vs. herbivorous animals using YOLOv8.
- **`Car_Colour_Detection/`**: Vehicle and pedestrian detection with HSV-based color classification using YOLOv8.
- **`Drowsiness_Detection_Model/`**: Driver drowsiness monitor with facial mesh tracking (EAR calculation) and native alarm system.
- **`Nationality_Detection_Model/`**: Facial detection with nationality, emotion, age, and dress color estimation.
- **`Sign_Language_Detection/`**: Landmark-based ASL sign classifier using MediaPipe and a Scikit-Learn MLP Neural Network.
- **`run_projects.bat`**: An interactive Windows batch script to launch any of the 5 internship desktop projects instantly.

---

## 1. ✋ Sign Language to Text Conversion (Main Training Project)
### **Problem Statement**
Communication barrier between the deaf/mute community and the general public. This project aims to translate sign language gestures into text in real-time.

### **Methodology**
- **Hand Detection & Tracking**: Utilizes Google's **MediaPipe Hands** to detect and crop hands from the webcam feed.
- **Model Training**: A 3-layer Convolutional Neural Network (CNN) built with **TensorFlow / Keras** trained on preprocessed sign gesture images.
- **Web App Integration**: **Flask** micro-framework is used to serve the web application.
- **Real-Time Feed**: Captures frames from webcam, detects/crops hand, preprocesses, and outputs predictions on a live-streamed feed.
- **Deployment**: Configured with **Docker** and `docker-compose.yml` for instant, containerized deployment.

### **How to Run**
1. Read the `data` file to download the dataset.
2. Install dependencies: `pip install -r requirements.txt` (or use Docker: `docker-compose up --build`).
3. Run the server: `python app.py` and open `http://localhost:5000`.

---

## 2. 🦁 Animal Detection & Classification (YOLOv8)
### **Problem Statement**
Automating the identification of wildlife and separating carnivorous animals (e.g. lions, tigers) from herbivorous ones for ecological safety monitoring.

### **Methodology & Features**
- Uses **Ultralytics YOLOv8** (both `yolov8n.pt` and classification `yolov8n-cls.pt`) for localization and classification.
- Implements rule-based logic to categorize species into Carnivores (Red bounding box) vs. Herbivores (Green bounding box).
- Automatically outputs results to the `output/` folder and shows an alert dialog with the count of carnivores detected.
- Built using **CustomTkinter** for a beautiful dark-themed GUI dashboard.

---

## 3. 🚗 Traffic Analytics: Vehicle & Color Detection (YOLOv8 + HSV)
### **Problem Statement**
Smart city traffic monitoring to track vehicle count, pedestrians, and identify car colors.

### **Methodology & Features**
- Uses **YOLOv8** to detect cars, buses, trucks, and pedestrians.
- Crops the vehicle region of interest (ROI) and utilizes **HSV Color Space** pixel analysis (Hue/Saturation/Value ranges) to identify the dominant vehicle color (Red, Blue, White, Black, etc.).
- Bounding boxes are dynamically colored matching the vehicle's actual color.
- Displays live counters for cars and pedestrians detected.

---

## 4. 😴 Driver Drowsiness & Sleep Monitor (MediaPipe + EAR)
### **Problem Statement**
Preventing road accidents caused by driver fatigue and microsleep.

### **Methodology & Features**
- Uses **MediaPipe Face Mesh** to track 3D coordinates of eyes in real time.
- Calculates **Eye Aspect Ratio (EAR)** using Euclidean distances of eye landmarks.
- If the EAR falls below a threshold (0.22) for more than 1 second, it triggers a native warning alarm using Windows **Winsound API**.
- Includes a complete session log tracking sleep durations.

---

## 5. 🧑‍🤝‍🧑 Nationality & Emotion Analytics Simulator
### **Problem Statement**
Providing demographic and sentiment insights from face images for retail analytics or security checkpoints.

### **Methodology & Features**
- Detects faces using **OpenCV Haar Cascades**.
- Employs a simulated prediction engine to model statistics of nationalities (Indian, US, African, European, Asian) and associated emotions (Happy, Neutral, Angry).
- Implements specific demographic conditional logic (e.g., estimating age and dress color conditionally based on nationality).

---

## 6. ✍️ Landmark-based Sign Language Classifier (MediaPipe + MLP)
### **Problem Statement**
A lightweight, privacy-focused alternative to image-based sign language translation that uses digital skeleton models.

### **Methodology & Features**
- Uses **MediaPipe Hands** to convert hand shape into a 21-point 3D coordinate landmark skeleton (63 flat features).
- Trained using a **Scikit-Learn Multi-Layer Perceptron (MLP)** Neural Network.
- Includes a training script (`train_model.py`) that auto-compiles training datasets and serializes the model to `models/sign_language_model.pkl` using **Pickle**.
- Highly accurate and operates with minimal CPU resource usage compared to deep CNNs.

---

## 🛠️ Global Requirements & Setup

### **Prerequisites**
- Python 3.8 to 3.11 (Python 3.10 recommended)
- Windows OS (required for the launcher batch script and the Winsound warning alarm)

### **Installation**
You can install all necessary packages globally or inside a virtual environment.

```bash
# Clone the repository
git clone https://github.com/nightfury217836/Sign-Language-to-Text-Conversion.git
cd Sign-Language-to-Text-Conversion

# Create a virtual environment
python -m venv venv
venv\Scripts\activate

# Install requirements for all projects
pip install opencv-python numpy pillow customtkinter ultralytics mediapipe scikit-learn Flask tensorflow keras
```

### **Running the Internship Suite**
Double-click `run_projects.bat` or run it from the terminal to open the interactive menu and launch any of the 5 internship dashboards:
```cmd
run_projects.bat
```

---
*Created by Nihal for the AI & Machine Learning Internship program.*
