# Car Colour Detection

Detects cars and people in traffic images/videos. Blue cars are marked with RED rectangles, while other colored cars are marked with BLUE rectangles. It also counts the total number of cars and people.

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
- Detects cars and people (using OpenCV Haar Cascades as a placeholder).
- Color classification for cars.
- CustomTkinter UI for video and image analysis.
- Live counters for cars and people detected.
