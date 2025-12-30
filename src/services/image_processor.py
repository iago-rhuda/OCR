# src/services/image_processor.py
import cv2
import numpy as np
import os
from ultralytics import YOLO

class ImageProcessor:
    def __init__(self):
        # Ensures debug folder
        os.makedirs("data/debug", exist_ok=True)
        
        # LOAD YOUR TRAINED MODEL
        # Ensure best.pt is in the project root (next to main.py)
        if os.path.exists("best.pt"):
            print("AI: Loading custom YOLO model (best.pt)...")
            self.model = YOLO("best.pt")
        else:
            print("WARNING: best.pt not found. Downloading generic YOLOv8n (worse performance).")
            self.model = YOLO("yolov8n.pt")

    @staticmethod
    def load_image_from_bytes(image_data: bytes) -> np.ndarray:
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Invalid image")
        return img

    def process(self, image: np.ndarray, debug_name: str = "") -> np.ndarray:
            orig = image.copy()
            h, w, _ = orig.shape
            
            # 1. YOLO INFERENCE
            results = self.model(image, conf=0.25, verbose=False)
            detected_box = None
            
            for r in results:
                boxes = r.boxes
                if len(boxes) > 0:
                    areas = [(box.xyxy[0][2] - box.xyxy[0][0]) * (box.xyxy[0][3] - box.xyxy[0][1]) for box in boxes]
                    max_idx = np.argmax(areas)
                    detected_box = boxes[max_idx].xyxy[0].cpu().numpy()

            final_img = None

            if detected_box is not None:
                x1, y1, x2, y2 = map(int, detected_box)
                x1, y1 = max(0, x1 - 10), max(0, y1 - 10)
                x2, y2 = min(w, x2 + 10), min(h, y2 + 10)
                
                crop = orig[y1:y2, x1:x2]
                crop = cv2.resize(crop, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
                crop = cv2.fastNlMeansDenoisingColored(crop, None, 10, 10, 7, 21)

                if debug_name: cv2.imwrite(f"data/debug/{debug_name}_2_crop_upscaled.jpg", crop)
                final_img = crop
            else:
                print("DEBUG: YOLO failed. Using full image.")
                final_img = orig

            # 2. POST-PROCESSING
            gray = cv2.cvtColor(final_img, cv2.COLOR_BGR2GRAY)
            
            # CLAHE (Improves local illumination)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            
            # --- NEW: Sharpening Kernel ---
            # This forces letter edges to become "hard"
            kernel = np.array([[0, -1, 0],
                            [-1, 5,-1],
                            [0, -1, 0]])
            sharpened = cv2.filter2D(enhanced, -1, kernel)
            
            if debug_name: cv2.imwrite(f"data/debug/{debug_name}_3_sharp.jpg", sharpened)

            # Otsu Binarization
            _, binary = cv2.threshold(sharpened, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            return binary
