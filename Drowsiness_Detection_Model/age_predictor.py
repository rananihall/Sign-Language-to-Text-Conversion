import random

class AgePredictor:
    def __init__(self):
        # In a real scenario, load an age prediction model like OpenCV DNN ResNet
        pass
        
    def predict_age(self, face_image):
        """Mock age prediction for demonstration"""
        # Returns a random age between 15 and 65
        return random.randint(15, 65)
