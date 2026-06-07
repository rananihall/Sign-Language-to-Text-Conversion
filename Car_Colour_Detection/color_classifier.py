import numpy as np
import cv2

class ColorClassifier:
    def __init__(self):
        # Basic Hue ranges in HSV
        self.colors = {
            "Red": ([0, 50, 50], [10, 255, 255]),
            "Orange": ([11, 50, 50], [25, 255, 255]),
            "Yellow": ([26, 50, 50], [35, 255, 255]),
            "Green": ([36, 50, 50], [85, 255, 255]),
            "Blue": ([86, 50, 50], [125, 255, 255]),
            "Violet": ([126, 50, 50], [160, 255, 255]),
            "Pink": ([161, 50, 50], [179, 255, 255])
        }

    def get_color(self, roi):
        if roi.size == 0:
            return "Unknown", (200, 200, 200)
            
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        # We sample the center region of the bounding box to avoid background colors
        h, w = hsv.shape[:2]
        ch, cw = h // 2, w // 2
        crop_h, crop_w = h // 4, w // 4
        center_hsv = hsv[max(0, ch - crop_h):min(h, ch + crop_h), max(0, cw - crop_w):min(w, cw + crop_w)]
        
        if center_hsv.size == 0:
             center_hsv = hsv
             
        # Check white, black, gray first by Saturation and Value
        mean_s = np.mean(center_hsv[:,:,1])
        mean_v = np.mean(center_hsv[:,:,2])
        if mean_v < 40:
            return "Black", (0, 0, 0)
        elif mean_s < 40 and mean_v > 200:
            return "White", (255, 255, 255)
        elif mean_s < 50 and 40 <= mean_v <= 200:
            return "Gray", (128, 128, 128)
            
        max_count = 0
        dominant_color = "Unknown"
        
        for color_name, (lower, upper) in self.colors.items():
            lower_np = np.array(lower)
            upper_np = np.array(upper)
            mask = cv2.inRange(center_hsv, lower_np, upper_np)
            count = cv2.countNonZero(mask)
            if count > max_count:
                max_count = count
                dominant_color = color_name
                
        # If no dominant color is found, fallback to gray
        if max_count == 0 and dominant_color == "Unknown":
             dominant_color = "Gray"
                
        # Setting display colors (BGR) for bounding boxes
        color_map = {
            "Red": (0, 0, 255), "Orange": (0, 165, 255), "Yellow": (0, 255, 255),
            "Green": (0, 255, 0), "Blue": (255, 0, 0), "Violet": (255, 0, 139),
            "Pink": (203, 192, 255), "Black": (0, 0, 0), "White": (255, 255, 255),
            "Gray": (128, 128, 128)
        }
        bgr_code = color_map.get(dominant_color, (200, 200, 200))
        
        return dominant_color, bgr_code
