from ultralytics import YOLO

model = YOLO("best.pt")  # your trained model

def detect_logo(image):
    results = model(image)

    boxes = []
    for r in results:
        for box in r.boxes:
            x1, y1, x2, y2 = box.xyxy[0]
            conf = box.conf[0]
            cls = int(box.cls[0])
            boxes.append((x1, y1, x2, y2, conf, cls))

    return boxes