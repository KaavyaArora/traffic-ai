from ultralytics import YOLO
import cv2
import os

# Load model (make sure path is correct)
MODEL_PATH = "yolov8n.pt"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"YOLO model not found at {MODEL_PATH}")

model = YOLO(MODEL_PATH)

VEHICLE_CLASSES = ["car", "bus", "truck", "motorcycle"]

def detect_vehicles(image_path):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    results = model(image_path)

    counts = {cls: 0 for cls in VEHICLE_CLASSES}

    for r in results:
        if r.boxes is None:
            continue

        for box in r.boxes:
            cls_id = int(box.cls[0].item())  # safer
            label = model.names[cls_id]

            if label in counts:
                counts[label] += 1

    return counts


if __name__ == "__main__":
    img = "test.jpg"
    counts = detect_vehicles(img)
    print("Detected:", counts)