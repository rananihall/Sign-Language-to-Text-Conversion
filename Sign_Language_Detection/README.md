# Sign Language Detection

Detects sign language gestures using Mediapipe Hand Tracking.
It features a time validator to ensure the system is ONLY available between 6:00 PM and 10:00 PM.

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
- Real-time hand tracking and basic gesture prediction (mocked for demo).
- Validates system time (6 PM to 10 PM constraint).
- CustomTkinter UI for camera feed and live prediction text.
