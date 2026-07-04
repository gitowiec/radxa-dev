#!/usr/bin/env python3
import cv2
import time

# Common format/resolution combinations (extend based on your v4l2-ctl output)
formats = [
    ("NV12", 640, 480),
    ("NV12", 1280, 720),
    ("NV12", 1920, 1080),
    ("YUYV", 640, 480),
    ("YUYV", 1280, 720),
    ("YUYV", 1920, 1080),
    ("BGR3", 640, 480),
    ("BGR3", 1280, 720),
    ("BGR3", 1920, 1080),
    ("RGB3", 640, 480),
    ("RGB3", 1280, 720),
    ("RGB3", 1920, 1080),
]

devices = [0, 1]  # /dev/video0, /dev/video1

for dev in devices:
    print(f"\n===== Testing device /dev/video{dev} =====")
    for fmt, w, h in formats:
        pipeline = (
            f"v4l2src device=/dev/video{dev} ! "
            f"video/x-raw,format={fmt},width={w},height={h} ! "
            "videoconvert ! video/x-raw,format=BGR ! "
            "appsink drop=true sync=false"
        )
        print(f"Trying: {fmt} {w}x{h}", end=" ... ")
        cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"OK! Frame shape: {frame.shape}")
                cv2.imwrite(f"success_{dev}_{fmt}_{w}x{h}.jpg", frame)
                print(f"   Saved success_{dev}_{fmt}_{w}x{h}.jpg")
            else:
                print("Opened but failed to read frame")
            cap.release()
        else:
            print("Pipeline open failed")
        time.sleep(0.2)  # avoid hammering the driver
