import cv2
import os

def resize_image(image, max_width=800, max_height=600):
    """Resizes an image while maintaining aspect ratio."""
    h, w = image.shape[:2]
    if w > max_width or h > max_height:
        scale = min(max_width / w, max_height / h)
        return cv2.resize(image, (int(w * scale), int(h * scale)))
    return image

def save_output(image, filename="output.jpg"):
    """Saves the output image to the output directory."""
    out_dir = "output"
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
    filepath = os.path.join(out_dir, filename)
    cv2.imwrite(filepath, image)
    return filepath
