import random
import cv2

class NationalityModel:
    def __init__(self, emotion_detector):
        self.emotion_detector = emotion_detector
        self.nationalities = ['Indian', 'United States', 'African', 'European', 'Asian']
        self.dress_colors = ['Red', 'Blue', 'Black', 'White', 'Green', 'Yellow']
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    def process_image(self, image):
        """
        Process the image to detect nationality and other conditional features.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) == 0:
            return {'Error': 'No face detected in the image. Please upload a clear face.'}
            
        # Using the first detected face for prediction
        x, y, w, h = faces[0]
        face_roi = image[y:y+h, x:x+w]

        # Mock prediction
        nationality = random.choice(self.nationalities)
        emotion = self.emotion_detector.predict_emotion(face_roi)
        
        results = {
            'nationality': nationality,
            'emotion': emotion
        }
        
        # Conditional Logic Based on Task Requirements
        if nationality == 'Indian':
            results['age'] = str(random.randint(20, 60))
            results['dress_color'] = random.choice(self.dress_colors)
            
        elif nationality == 'United States':
            results['age'] = str(random.randint(20, 60))
            
        elif nationality == 'African':
            results['dress_color'] = random.choice(self.dress_colors)
            
        return results
