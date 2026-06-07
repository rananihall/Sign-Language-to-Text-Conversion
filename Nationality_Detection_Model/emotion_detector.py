import random

class EmotionDetector:
    def __init__(self):
        self.emotions = ['Happy', 'Sad', 'Angry', 'Surprised', 'Neutral']

    def predict_emotion(self, face_image):
        """Mock emotion prediction."""
        return random.choice(self.emotions)
