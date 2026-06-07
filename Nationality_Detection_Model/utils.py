import cv2

def resize_image(image, max_width=600, max_height=400):
    """Resizes an image while maintaining aspect ratio."""
    h, w = image.shape[:2]
    if w > max_width or h > max_height:
        scale = min(max_width / w, max_height / h)
        return cv2.resize(image, (int(w * scale), int(h * scale)))
    return image

def format_results(predictions):
    """Formats prediction dictionary into readable text."""
    text = ""
    for key, val in predictions.items():
        text += f"{key.capitalize()}: {val}\n"
    return text
