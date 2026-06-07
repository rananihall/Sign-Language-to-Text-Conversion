import cv2
import mediapipe as mp
import numpy as np
import time
import winsound

def calculate_ear(eye_points):
    """Calculate the Eye Aspect Ratio (EAR)"""
    if len(eye_points) < 6: return 0.0
    
    A = np.linalg.norm(np.array(eye_points[1]) - np.array(eye_points[5]))
    B = np.linalg.norm(np.array(eye_points[2]) - np.array(eye_points[4]))
    C = np.linalg.norm(np.array(eye_points[0]) - np.array(eye_points[3]))
    
    if C == 0: return 0.0
    return (A + B) / (2.0 * C)

class DrowsinessDetector:
    def __init__(self):
        print("DEBUG: Initializing Mediapipe Face Mesh...")
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=5,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # EAR threshold indicating sleeping/drowsiness
        self.EAR_THRESHOLD = 0.22
        
        # Mediapipe eye landmark indices
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]
        
        self.sleep_start = None
        self.drowsiness_report = []

    def detect(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        detections = []
        sleeping_count = 0
        total_count = 0
        
        if results.multi_face_landmarks:
            h, w, _ = frame.shape
            total_count = len(results.multi_face_landmarks)
            
            for face_landmarks in results.multi_face_landmarks:
                # Get bounding box from landmarks
                x_coords = [int(lm.x * w) for lm in face_landmarks.landmark]
                y_coords = [int(lm.y * h) for lm in face_landmarks.landmark]
                x1, y1 = max(0, min(x_coords)), max(0, min(y_coords))
                x2, y2 = min(w, max(x_coords)), min(h, max(y_coords))
                
                # Extract eye coordinates
                left_eye_pts = [(int(face_landmarks.landmark[i].x * w), int(face_landmarks.landmark[i].y * h)) for i in self.LEFT_EYE]
                right_eye_pts = [(int(face_landmarks.landmark[i].x * w), int(face_landmarks.landmark[i].y * h)) for i in self.RIGHT_EYE]
                
                left_ear = calculate_ear(left_eye_pts)
                right_ear = calculate_ear(right_eye_pts)
                avg_ear = (left_ear + right_ear) / 2.0
                
                is_sleeping = avg_ear < self.EAR_THRESHOLD
                if is_sleeping:
                    sleeping_count += 1
                    
                detections.append({
                    'box': (x1, y1, x2 - x1, y2 - y1),
                    'is_sleeping': is_sleeping,
                    'ear': avg_ear
                })
                
        # Drowsiness logic and beep
        if sleeping_count > 0:
            if self.sleep_start is None:
                self.sleep_start = time.time()
                # Beep on new sleeping detection
                try:
                    winsound.Beep(1000, 200)
                except:
                    pass
        else:
            if self.sleep_start is not None:
                duration = time.time() - self.sleep_start
                if duration >= 1.0: # Log only if slept for at least 1 sec
                    timestamp = time.strftime("%H:%M:%S")
                    self.drowsiness_report.append(f"[{timestamp}] Slept for {duration:.1f}s")
                self.sleep_start = None
                
        return detections, total_count, sleeping_count

    def draw_annotations(self, frame, detections):
        if not detections:
            cv2.putText(frame, "No faces detected", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            return frame
            
        for det in detections:
            x, y, bw, bh = det['box']
            is_sleeping = det['is_sleeping']
            ear = det['ear']
            
            color = (0, 0, 255) if is_sleeping else (0, 255, 0)
            status = "Sleeping" if is_sleeping else "Awake"
            
            label = f"{status} | EAR: {ear:.2f}"
            
            cv2.rectangle(frame, (x, y), (x + bw, y + bh), color, 2)
            cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
        return frame

    def get_report(self):
        return self.drowsiness_report
