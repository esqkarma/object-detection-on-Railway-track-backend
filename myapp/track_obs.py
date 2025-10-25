import cv2
from ultralytics import YOLO
from datetime import datetime
import os
import time
import numpy as np
from shapely.geometry import Point, Polygon
from DBConnection import Db

# ---------- CONFIG ----------
VIDEO_PATH = r"C:\Users\VIPIN KARMA\Videos\NVIDIA\videoplayback.mp4"
YOLO_WEIGHTS = "yolov8n.pt"
MEDIA_DIR = r"C:\Riss projects 2025\Railway\Media"
OUTPUT_EVIDENCE_DIR = os.path.join(MEDIA_DIR, "alerts")

WATCH_CLASSES = {"person", "car", "dog", "bicycle", "motorcycle", "truck"}
CONF_THRESHOLD = 0.35
ALERT_COOLDOWN = 5.0

# ---------- PREP ----------
os.makedirs(OUTPUT_EVIDENCE_DIR, exist_ok=True)
model = YOLO(YOLO_WEIGHTS)
db = Db()
last_alert_time = {}

# ---------- HELPER FUNCTIONS ----------
def is_on_track(cx, cy, track_poly):
    return track_poly.contains(Point(cx, cy))

def detect_track_polygon(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5,5), 0)
    edges = cv2.Canny(blur, 50, 150)

    lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=200, maxLineGap=50)
    if lines is None:
        return None

    left_lines, right_lines = [], []
    for line in lines:
        x1, y1, x2, y2 = line[0]
        slope = float('inf') if x2 == x1 else (y2 - y1)/(x2 - x1)
        if slope < 0:
            left_lines.append(line[0])
        else:
            right_lines.append(line[0])

    if not left_lines or not right_lines:
        return None

    left_x = min([l[0] for l in left_lines])
    left_y_top = min([l[1] for l in left_lines])
    left_y_bottom = max([l[3] for l in left_lines])

    right_x = max([l[0] for l in right_lines])
    right_y_top = min([l[1] for l in right_lines])
    right_y_bottom = max([l[3] for l in right_lines])

    polygon_pts = [
        (left_x, left_y_top),
        (right_x, right_y_top),
        (right_x, right_y_bottom),
        (left_x, left_y_bottom)
    ]
    return Polygon(polygon_pts)

def save_evidence_image(frame, cls_name, frame_no):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{cls_name}_{timestamp}_frame{frame_no}.jpg"
    full_path = os.path.join(OUTPUT_EVIDENCE_DIR, filename)
    cv2.imwrite(full_path, frame)
    # Return relative path for DB
    return f"alerts/{filename}"

# ---------- VIDEO LOOP ----------
cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    raise SystemExit(f"Cannot open video {VIDEO_PATH}")

frame_no = 0
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    frame_no += 1

    results = model(frame)
    TRACK_POLY = detect_track_polygon(frame)
    if TRACK_POLY:
        pts = [(int(x), int(y)) for x, y in TRACK_POLY.exterior.coords]
        cv2.polylines(frame, [np.array(pts)], isClosed=True, color=(0, 255, 255), thickness=2)

    for box in results[0].boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        conf = float(box.conf[0])
        cls_idx = int(box.cls[0])
        if conf < CONF_THRESHOLD:
            continue

        cls_name = model.names[cls_idx]
        cx, cy = (x1 + x2)/2, (y1 + y2)/2

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{cls_name} {conf:.2f}", (x1, y1-6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0),1)

        if cls_name in WATCH_CLASSES and TRACK_POLY and is_on_track(cx, cy, TRACK_POLY):
            now = time.time()
            key = cls_name
            last = last_alert_time.get(key, 0)
            if now - last >= ALERT_COOLDOWN:
                last_alert_time[key] = now

                # Save image and get relative path
                image_path = save_evidence_image(frame, cls_name, frame_no)

                # Insert into DB
                message = f"Detected {cls_name} on track"
                type_val = "obstacle"
                date_time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                q = f"""
                INSERT INTO myapp_alerts (message, type, image, date_time, CRIMINAL_id)
                VALUES ('{message}', '{type_val}', '{image_path}', '{date_time_str}', '{0}')
                """
                db.insert(q)
                cv2.putText(frame, "ALERT: " + cls_name, (50,50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,0,255), 2)

    cv2.imshow("Railway Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
