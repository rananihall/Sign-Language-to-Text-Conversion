import cv2
from ultralytics import YOLO

class AnimalDetector:
    def __init__(self):
        print("DEBUG: Loading YOLOv8 models...")
        self.det_model = YOLO('yolov8n.pt') # For bounding boxes
        self.cls_model = YOLO('yolov8n-cls.pt') # For ImageNet classification (includes tiger, etc)
        
    def detect(self, frame):
        print("DEBUG: Detection Started...")
        # Get bounding boxes
        results = self.det_model(frame, verbose=False)[0]
        
        detections = []
        animal_count = 0
        
        for box in results.boxes:
            cls_id = int(box.cls[0])
            
            # Filter for animal classes in COCO: bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe
            if cls_id in [14, 15, 16, 17, 18, 19, 20, 21, 22, 23]:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                w, h = x2 - x1, y2 - y1
                
                # Crop and classify with high accuracy classification model, with extra padding for context
                roi = frame[max(0, y1-30):min(frame.shape[0], y2+30), max(0, x1-30):min(frame.shape[1], x2+30)]
                
                label = "Unknown"
                if roi.size > 0:
                    cls_results = self.cls_model(roi, verbose=False)[0]
                    label = cls_results.names[cls_results.probs.top1].split(',')[0].capitalize()
                
                animal_count += 1
                detections.append({
                    'box': (x1, y1, w, h),
                    'label': label,
                })
        
        print(f"DEBUG: Detection Completed. Found {animal_count} animals.")
        return detections, animal_count

    def draw_boxes(self, frame, results):
        if not results:
            cv2.putText(frame, "No animals detected", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            return frame
            
        for res in results:
            x, y, w, h = res['box']
            label = res['label']
            
            color = (0, 215, 255) # Gold color
            
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 3)
            
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_DUPLEX, 0.8, 2)
            cv2.rectangle(frame, (x, y - 30), (x + tw + 10, y), color, -1)
            cv2.putText(frame, label, (x + 5, y - 5), cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 0, 0), 2)
            
        return frame
