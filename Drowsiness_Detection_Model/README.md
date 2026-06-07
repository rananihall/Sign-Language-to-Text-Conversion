# Drowsiness Detection Model

This project detects sleeping or drowsy persons using facial landmarks and predicts their approximate age.

## Setup
1. Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## Features
- Detects multiple people in the frame using OpenCV/Mediapipe.
- Marks sleeping persons with RED rectangles and awake persons with GREEN rectangles.
- Predicts the age of the detected persons (placeholder mock logic used for demonstration).
- CustomTkinter GUI for processing Image, Video, or Webcam.
