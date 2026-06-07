# Nationality Detection Model

Predicts Nationality and Emotion from an uploaded image. It uses specific rule-based conditions depending on the detected nationality (e.g., if Indian, predict age and dress color too).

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
- CustomTkinter UI for image upload and result preview.
- Conditional prediction logic based on Nationality.
- Mock classification logic (can be replaced with an actual CNN).
