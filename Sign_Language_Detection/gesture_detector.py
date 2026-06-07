import cv2
import mediapipe as mp
import time
import os
import pickle

class GestureDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Sequence, spelling, and sentence tracking
        self.sequence = []
        self.sentence = []
        self.current_spelled_word = ""
        self.last_detection_time = time.time()
        
        # Standard dictionary of common words for spelling prediction & correction
        self.vocabulary = [
            "hello", "good", "one", "victory", "love", "fist", "happy", "beautiful", "deaf", 
            "sign", "language", "internship", "project", "model", "python", "computer", "vision", 
            "camera", "webcam", "friend", "family", "today", "school", "work", "play", "home", 
            "food", "water", "help", "time", "day", "people", "name", "where", "what", "when", 
            "why", "how", "smart", "traffic", "color", "car", "animal", "drowsy", "live", "like"
        ]
        
        # Attempt to load trained ML model if it exists
        self.ml_model = None
        self.model_path = os.path.join(os.path.dirname(__file__), "models", "sign_language_model.pkl")
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, "rb") as f:
                    self.ml_model = pickle.load(f)
                print("DEBUG: Successfully loaded trained Machine Learning model!")
            except Exception as e:
                print(f"DEBUG: Error loading ML model: {e}")
        
    def get_finger_states(self, hand_landmarks, hand_type="Right"):
        import math
        finger_states = []
        
        # 1. Rotation-Invariant Thumb Check using anchor point (INDEX_FINGER_MCP, Landmark 5)
        # Normalized by palm size (distance between WRIST and MIDDLE_FINGER_MCP)
        wrist = hand_landmarks.landmark[self.mp_hands.HandLandmark.WRIST]
        middle_mcp = hand_landmarks.landmark[self.mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
        thumb_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP]
        index_mcp = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_MCP]
        
        palm_size = math.hypot(wrist.x - middle_mcp.x, wrist.y - middle_mcp.y)
        if palm_size == 0:
            palm_size = 0.01
            
        thumb_distance = math.hypot(thumb_tip.x - index_mcp.x, thumb_tip.y - index_mcp.y)
        
        # Thumb is extended if its distance from the index knuckle is large enough relative to palm size
        is_thumb_extended = 1 if (thumb_distance > palm_size * 0.38) else 0
        finger_states.append(is_thumb_extended)
        
        # 2. Completely Rotation-Invariant Finger Check for the other 4 fingers
        # Compares Knuckle-to-Tip distance with Knuckle-to-PIP distance
        def is_extended(tip_idx, pip_idx, mcp_idx):
            tip = hand_landmarks.landmark[tip_idx]
            pip = hand_landmarks.landmark[pip_idx]
            mcp = hand_landmarks.landmark[mcp_idx]
            
            dist_tip = math.hypot(tip.x - mcp.x, tip.y - mcp.y)
            dist_pip = math.hypot(pip.x - mcp.x, pip.y - mcp.y)
            
            return 1 if dist_tip > dist_pip * 1.25 else 0

        # Index
        finger_states.append(is_extended(self.mp_hands.HandLandmark.INDEX_FINGER_TIP, self.mp_hands.HandLandmark.INDEX_FINGER_PIP, self.mp_hands.HandLandmark.INDEX_FINGER_MCP))
        # Middle
        finger_states.append(is_extended(self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP, self.mp_hands.HandLandmark.MIDDLE_FINGER_PIP, self.mp_hands.HandLandmark.MIDDLE_FINGER_MCP))
        # Ring
        finger_states.append(is_extended(self.mp_hands.HandLandmark.RING_FINGER_TIP, self.mp_hands.HandLandmark.RING_FINGER_PIP, self.mp_hands.HandLandmark.RING_FINGER_MCP))
        # Pinky
        finger_states.append(is_extended(self.mp_hands.HandLandmark.PINKY_TIP, self.mp_hands.HandLandmark.PINKY_PIP, self.mp_hands.HandLandmark.PINKY_MCP))
                
        return finger_states

    def _get_closest_word(self, word):
        if not word:
            return ""
        word_lower = word.lower()
        best_word = word
        min_distance = 999
        
        for vocab_word in self.vocabulary:
            n, m = len(word_lower), len(vocab_word)
            dp = [[0] * (m + 1) for _ in range(n + 1)]
            for i in range(n + 1):
                dp[i][0] = i
            for j in range(m + 1):
                dp[0][j] = j
                
            for i in range(1, n + 1):
                for j in range(1, m + 1):
                    if word_lower[i-1] == vocab_word[j-1]:
                        dp[i][j] = dp[i-1][j-1]
                    else:
                        dp[i][j] = min(dp[i-1][j] + 1,
                                       dp[i][j-1] + 1,
                                       dp[i-1][j-1] + 1)
            distance = dp[n][m]
            
            if distance < min_distance and distance <= max(1, len(word_lower) // 2):
                min_distance = distance
                best_word = vocab_word
                
        return best_word.capitalize() if len(word) > 1 else word.upper()

    def _get_autocomplete_suggestions(self, word):
        if not word:
            return []
        word_lower = word.lower()
        suggestions = [w for w in self.vocabulary if w.startswith(word_lower)]
        return [s.capitalize() for s in suggestions[:3]]

    def predict_gesture(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        prediction = None
        states = [0, 0, 0, 0, 0]
        
        if results.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(results.multi_hand_landmarks):
                self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                
                hand_type = "Right"
                if results.multi_handedness and i < len(results.multi_handedness):
                    hand_type = results.multi_handedness[i].classification[0].label
                
                states = self.get_finger_states(hand_landmarks, hand_type)
                
                # Use machine learning model if loaded, otherwise fall back to heuristics
                if self.ml_model:
                    try:
                        features = []
                        for lm in hand_landmarks.landmark:
                            features.extend([lm.x, lm.y, lm.z])
                        prediction = self.ml_model.predict([features])[0]
                    except Exception as e:
                        print(f"DEBUG: ML prediction error: {e}")
                        self.ml_model = None  # fallback on error
                
                # Heuristic Fallback
                if not prediction or prediction == "None":
                    # High-fidelity Mapping to Letters and Words
                    if states == [1, 0, 0, 0, 0]:
                        prediction = "A"        # Thumb extended (A)
                    elif states == [0, 1, 1, 1, 1]:
                        prediction = "B"        # Flat hand with thumb folded (B)
                    elif states == [1, 1, 1, 0, 0] or states == [1, 1, 1, 1, 0]:
                        prediction = "C"        # Curved ASL C gesture
                    elif states == [0, 1, 0, 0, 0]:
                        prediction = "D"        # Index extended (D)
                    elif states == [0, 0, 1, 1, 1]:
                        prediction = "F"        # Three fingers extended (F)
                    elif states == [0, 0, 0, 0, 1]:
                        prediction = "I"        # Pinky extended (I)
                    elif states == [1, 1, 0, 0, 0]:
                        prediction = "L"        # L-shape with thumb & index (L)
                    elif states == [0, 1, 1, 0, 0]:
                        prediction = "V"        # Victory / V
                    elif states == [1, 0, 0, 0, 1]:
                        prediction = "Y"        # Thumb and Pinky extended (Y)
                    elif states == [0, 1, 1, 1, 0]:
                        prediction = "W"        # W gesture
                    elif states == [1, 1, 1, 1, 1]:
                        prediction = "Hello"    # Full open hand (Hello)
                    elif states == [1, 1, 0, 0, 1] or states == [0, 1, 0, 0, 1]:
                        prediction = "I Love You"
                    elif states == [0, 0, 0, 0, 0]:
                        prediction = "Fist"     # Fist (Fist acts as Space)
                    else:
                        prediction = None

        # Draw a sleek semi-transparent banner at the top of the frame for active status
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], 50), (26, 26, 46), -1) # Dark theme matching GUI
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
        # Add a subtle neon accent line below the banner
        cv2.line(frame, (0, 50), (frame.shape[1], 50), (255, 210, 0), 2) # Cyan accent (BGR)
        
        # Get autocomplete suggestions
        suggestions = self._get_autocomplete_suggestions(self.current_spelled_word)
        sug_text = f" | Sug: {suggestions}" if suggestions else ""
        spelling_display = f" | Spelling: {self.current_spelled_word}" if self.current_spelled_word else ""
        
        # Display current states, prediction, and spelling suggestions professionally
        status_text = f"Sign: {prediction if prediction else 'None'}{spelling_display}{sug_text}"
        cv2.putText(frame, status_text, (20, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA)
                    
        # Sentence logic: Robust flickering protection & Word-by-word spelling predictions
        if prediction:
            self.sequence.append(prediction)
            if len(self.sequence) > 10:
                self.sequence.pop(0)
            
            # Calculate most common prediction in history
            from collections import Counter
            counts = Counter(self.sequence)
            word, freq = counts.most_common(1)[0]
            
            # Highly responsive yet robust frequency check
            required_freq = max(3, int(len(self.sequence) * 0.6))
            if freq >= required_freq and len(self.sequence) >= 4:
                if len(self.sentence) == 0 or self.sentence[-1] != word:
                    is_word = len(word) > 1 and word not in ["Fist"]
                    
                    if is_word:
                        # Direct Word input: Finalize any ongoing spelling first!
                        if self.current_spelled_word:
                            corrected = self._get_closest_word(self.current_spelled_word)
                            self.sentence.append(corrected)
                            self.sentence.append(" ")
                            self.current_spelled_word = ""
                            
                        # Append the direct word
                        self.sentence.append(word)
                        self.sentence.append(" ")
                    elif word == "Fist":
                        # Fist acts as Space/Enter to finalize spelling!
                        if self.current_spelled_word:
                            corrected = self._get_closest_word(self.current_spelled_word)
                            self.sentence.append(corrected)
                            self.current_spelled_word = ""
                        # Add a space to separate words
                        if len(self.sentence) > 0 and self.sentence[-1] != " ":
                            self.sentence.append(" ")
                    else:
                        # Letter input: Append directly to the active spelled word
                        if not self.current_spelled_word or self.current_spelled_word[-1] != word:
                            self.current_spelled_word += word
                        
                    self.sequence = [] # reset sequence after input is processed
            self.last_detection_time = time.time()
        else:
            # Drop hand / Space logic: if no hand detected for 1.5 seconds, finalize the spelling
            if time.time() - self.last_detection_time > 1.5:
                if self.current_spelled_word:
                    corrected = self._get_closest_word(self.current_spelled_word)
                    self.sentence.append(corrected)
                    self.current_spelled_word = ""
                if len(self.sentence) > 0 and self.sentence[-1] != " ":
                    self.sentence.append(" ")
                self.last_detection_time = time.time()

        # Format display sentence beautifully by joining all elements, including active spelling
        active_spelled = self.current_spelled_word
        sentence_str = "".join(self.sentence) + active_spelled
        # Clean up leading/trailing and consecutive double spaces
        display_sentence = " ".join(sentence_str.split())
        
        # Keep trailing space if user just ended a word
        if sentence_str.endswith(" ") and not display_sentence.endswith(" "):
            display_sentence += " "
                 
        return frame, prediction if prediction else "None", display_sentence
        
    def clear_sentence(self):
        self.sentence = []
        self.sequence = []
        self.current_spelled_word = ""
