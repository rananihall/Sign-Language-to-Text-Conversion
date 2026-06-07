import cv2
from ultralytics import YOLO

class VehicleDetector:
    def __init__(self, color_classifier):
        print("DEBUG: Loading YOLOv8n model for vehicles...")
        self.color_classifier = color_classifier
        self.model = YOLO('yolov8n.pt')
        
        self.vehicle_ids = {2, 5, 7} # car, bus, truck
        self.person_id = 0

    def detect(self, frame):
        print("DEBUG: Vehicle Detection Started...")
        results = self.model(frame, verbose=False)[0]
        
        detections = []
        car_count = 0
        person_count = 0
        
        for box in results.boxes:
            cls_id = int(box.cls[0])
            
            if cls_id in self.vehicle_ids:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                w, h = x2 - x1, y2 - y1
                
                roi = frame[y1:y2, x1:x2]
                car_color = "Unknown"
                bgr_color = (200, 200, 200)
                if roi.size > 0:
                    car_color, bgr_color = self.color_classifier.get_color(roi)
                    
                car_count += 1
                detections.append({
                    'type': 'car',
                    'box': (x1, y1, w, h),
                    'color_name': car_color,
                    'bgr_code': bgr_color
                })
                    
            elif cls_id == self.person_id:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                w, h = x2 - x1, y2 - y1
                person_count += 1
                detections.append({
                    'type': 'person',
                    'box': (x1, y1, w, h)
                })
                
        print(f"DEBUG: Detection Completed. Cars: {car_count}, People: {person_count}")
        return detections, car_count, person_count

    def draw_annotations(self, frame, results):
        if not results:
            cv2.putText(frame, "No vehicles/people detected", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            return frame
            
        for res in results:
            x, y, w, h = res['box']
            obj_type = res['type']
            
            if obj_type == 'car':
                color = res['bgr_code']
                label = f"{res['color_name']} Car"
            else:
                color = (0, 255, 255) # Yellow for people
                label = "Person"
                
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 3)
            
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_DUPLEX, 0.7, 2)
            cv2.rectangle(frame, (x, y - 30), (x + tw + 10, y), color, -1)
            
            # Determine text color based on background brightness
            brightness = sum(color) / 3
            text_color = (0, 0, 0) if brightness > 150 else (255, 255, 255)
            
            cv2.putText(frame, label, (x + 5, y - 5), cv2.FONT_HERSHEY_DUPLEX, 0.7, text_color, 2)
            
        return frame
