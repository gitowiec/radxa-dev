import cv2
import mediapipe as mp
import time
import math

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def get_distance(p1, p2):
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

def detect_smile(landmarks):
    mouth_width = get_distance(landmarks[61], landmarks[291])
    mouth_height = get_distance(landmarks[13], landmarks[14])
    return (mouth_width / (mouth_height + 1e-6)) > 2.5

def main():
    print("Starting AI vision perception...")

    pipeline = (
        "v4l2src device=/dev/video1 en-awisp=1 en-largemode=1 ! "
        "video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 ! "
        "videoconvert ! video/x-raw,format=BGR ! "
        "appsink drop=true sync=false"
    )

    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        print("Failed to open GStreamer pipeline")
        return

    print("Camera opened, starting inference...\n")
    fps_start = time.time()
    fps_counter = 0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            # Downscale to 640x360 before passing to MediaPipe to reduce CPU load
            small = cv2.resize(frame, (640, 360))
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb)

            if results.multi_face_landmarks:
                state = "Smiling! 😄" if detect_smile(results.multi_face_landmarks[0].landmark) else "Neutral 😐"
            else:
                state = "No Face 🕵️"

            fps_counter += 1
            if time.time() - fps_start > 1.0:
                fps = fps_counter / (time.time() - fps_start)
                print(f"[{time.strftime('%H:%M:%S')}] FPS: {fps:.1f} | {state}")
                fps_counter = 0
                fps_start = time.time()

    except KeyboardInterrupt:
        print("\nStopped")
    finally:
        cap.release()
        face_mesh.close()

if __name__ == "__main__":
    main()
