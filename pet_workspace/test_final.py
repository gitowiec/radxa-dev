import cv2
import time

pipeline = (
    "v4l2src device=/dev/video1 en-awisp=1 en-largemode=1 ! "
    "video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)

if not cap.isOpened():
    print("Failed to open pipeline")
else:
    print("Pipeline opened, reading frame...")
    for _ in range(5):
        cap.read()
    ret, frame = cap.read()
    if ret:
        cv2.imwrite("final_test.jpg", frame)
        print(f"Frame captured! Resolution: {frame.shape[1]}x{frame.shape[0]}")
    else:
        print("Failed to read frame")
    cap.release()
