# Animal Detection Model

This project detects animals in images, videos, or via webcam. It uses a placeholder object detection logic mapping specific classes (like lion, tiger, dog) to "Carnivores" (highlighted with Red boxes) and others (like cow, elephant, horse) to "Herbivores" (highlighted with Green boxes).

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
- CustomTkinter GUI for uploading images/videos or starting webcam.
- Red boxes for carnivores, Green for herbivores/non-carnivores.
- Automatically saves processed outputs to the `output/` directory.
- Popup messages showing the total number of carnivorous animals detected.
