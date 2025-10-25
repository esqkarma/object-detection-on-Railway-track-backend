import cv2
import numpy as np
from DBConnection import Db
from datetime import datetime
import os
import base64

db = Db()

# Load known faces from database using OpenCV
qry = "SELECT * FROM `myapp_criminal`"
res = db.select(qry)

known_faces = []
known_ids = []

print("🔄 Loading known faces from database...")
for i in res:
    s = i['image']
    s = s.replace("/", "\\")
    pth = "C:\\Riss projects 2025\\Railway\\Media\\" + s

    try:
        # Method 1: Try OpenCV with different flags
        img = cv2.imread(pth, cv2.IMREAD_COLOR)
        if img is None:
            print(f"❌ OpenCV could not load: {pth}")
            continue

        # Convert BGR to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Store the actual image for template matching
        known_faces.append({
            'id': i['id'],
            'image': img_rgb,
            'name': i.get('name', 'Unknown')
        })
        known_ids.append(i['id'])
        print(f"✅ Loaded image: {pth} - Shape: {img_rgb.shape}")

    except Exception as e:
        print(f"❌ Error with {pth}: {e}")

print(f"✅ Loaded {len(known_faces)} known faces from database")


def currdate():
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")


def detect_faces_opencv(frame):
    """Detect faces using OpenCV's Haar Cascade"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    return faces


def compare_faces_template_matching(face1, face2):
    """Simple face comparison using template matching"""
    try:
        # Resize both faces to same size
        face1_resized = cv2.resize(face1, (100, 100))
        face2_resized = cv2.resize(face2, (100, 100))

        # Convert to grayscale for comparison
        face1_gray = cv2.cvtColor(face1_resized, cv2.COLOR_RGB2GRAY)
        face2_gray = cv2.cvtColor(face2_resized, cv2.COLOR_RGB2GRAY)

        # Calculate similarity using template matching
        result = cv2.matchTemplate(face1_gray, face2_gray, cv2.TM_CCOEFF_NORMED)
        similarity = np.max(result)

        print(f"🔍 Similarity score: {similarity:.3f}")  # Debug output

        return similarity > 0.4  # Lower threshold for better matching
    except Exception as e:
        print(f"❌ Template matching error: {e}")
        return False


def save_face_image(face_roi, criminal_id):
    """Save the detected face image and return the file path"""
    try:
        # Create alerts directory if it doesn't exist
        alerts_dir = "C:\\Riss projects 2025\\Railway\\Media\\alerts"
        if not os.path.exists(alerts_dir):
            os.makedirs(alerts_dir)

        # Generate filename with timestamp and criminal ID
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"criminal_{criminal_id}_{timestamp}.jpg"
        filepath = os.path.join(alerts_dir, filename)

        # Save the face image
        cv2.imwrite(filepath, face_roi)
        print(f"✅ Face image saved: {filepath}")

        # Return relative path for database
        return f"alerts/{filename}"

    except Exception as e:
        print(f"❌ Error saving face image: {e}")
        return ""


def image_to_base64(image):
    """Convert image to base64 string for database storage"""
    try:
        # Encode image to JPEG format in memory
        retval, buffer = cv2.imencode('.jpg', image)
        if retval:
            # Convert to base64 string
            image_base64 = base64.b64encode(buffer).decode('utf-8')
            return image_base64
        return ""
    except Exception as e:
        print(f"❌ Error converting image to base64: {e}")
        return ""


# === Webcam Setup ===
vid = cv2.VideoCapture(0)

if not vid.isOpened():
    print("❌ Error: Could not open webcam")
    exit()

print("✅ Webcam opened successfully")

# Set camera resolution
vid.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Cooldown to prevent spam alerts
last_alert_time = 0
alert_cooldown = 30  # seconds

print("🚀 Starting face detection... Press 'q' to quit")

# Debug: Test database connection first
try:
    test_qry = "SELECT NOW() as current_time"
    test_result = db.select(test_qry)
    print(f"✅ Database connection test: {test_result[0]['current_time']}")
except Exception as e:
    print(f"❌ Database connection failed: {e}")

while True:
    ret, frame = vid.read()
    if not ret or frame is None:
        print("⚠️ Failed to grab frame")
        continue

    display_frame = frame.copy()

    try:
        # Detect faces using OpenCV (more reliable)
        faces = detect_faces_opencv(frame)

        print(f"🔍 Found {len(faces)} faces using OpenCV")

        # Process each detected face
        for (x, y, w, h) in faces:
            # Extract face region
            face_roi = frame[y:y + h, x:x + w]
            face_roi_rgb = cv2.cvtColor(face_roi, cv2.COLOR_BGR2RGB)

            # Compare with known faces
            match_found = False
            criminal_id = None
            best_similarity = 0

            for known_face in known_faces:
                try:
                    # Compare faces and get similarity
                    if compare_faces_template_matching(face_roi_rgb, known_face['image']):
                        match_found = True
                        criminal_id = known_face['id']
                        print(f"🎯 MATCH FOUND with Criminal ID: {criminal_id}")
                        break
                except Exception as e:
                    print(f"❌ Comparison error: {e}")
                    continue

            # Draw rectangle and label
            if match_found:
                # Criminal detected - Red rectangle
                cv2.rectangle(display_frame, (x, y), (x + w, y + h), (0, 0, 255), 3)
                cv2.putText(display_frame, f"CRIMINAL: {criminal_id}",
                            (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                # Insert alert with cooldown
                current_time = datetime.now().timestamp()
                if (current_time - last_alert_time) > alert_cooldown:
                    try:
                        # Save the face image and get the file path
                        image_path = save_face_image(face_roi, criminal_id)

                        # Option 1: Store image path in database
                        qry = f"INSERT INTO myapp_alerts (CRIMINAL_id, message, type, date_time, image) VALUES ('{criminal_id}', 'Criminal Found', 'criminal', '{currdate()}', '{image_path}')"

                        # Option 2: If you want to store base64 encoded image directly in database
                        # image_base64 = image_to_base64(face_roi)
                        # qry = f"INSERT INTO myapp_alerts (CRIMINAL_id, message, type, date_time, image) VALUES ('{criminal_id}', 'Criminal Found', 'criminal', '{currdate()}', '{image_base64}')"

                        print(f"📊 Executing query: {qry}")  # Debug output
                        result = db.insert(qry)
                        print(f"🚨 ALERT: Criminal ID {criminal_id} detected! DB Result: {result}")
                        last_alert_time = current_time
                    except Exception as e:
                        print(f"❌ Database error: {e}")
            else:
                # Unknown person - Green rectangle
                cv2.rectangle(display_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(display_frame, "Unknown", (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    except Exception as e:
        print(f"❌ Frame processing error: {e}")
        continue

    # Display information
    cv2.putText(display_frame, f"Known Faces: {len(known_faces)} | Detected: {len(faces)}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(display_frame, "Press 'Q' to quit",
                (10, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # Display the video frame
    cv2.imshow('Criminal Detection System - OpenCV Only', display_frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Clean up
vid.release()
cv2.destroyAllWindows()
print("✅ Application closed successfully")