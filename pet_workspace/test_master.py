import cv2
import time

print("Forcing Allwinner ISP hardware engine to wake up IMX415...")

# Strategy 1: native 4K mode with en-awisp and en-largemode flags
# OpenCV reads 4K frames; we will downscale before passing to MediaPipe
pipeline_4k = (
    "v4l2src device=/dev/video1 en-awisp=1 en-largemode=1 ! "
    "video/x-raw,format=NV12,width=3840,height=2160,framerate=24/1 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

# Strategy 2: hardware-downscaled 1080P mode
pipeline_1080p = (
    "v4l2src device=/dev/video1 en-awisp=1 ! "
    "video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

pipelines = [
    ("[4K native ISP mode]", pipeline_4k),
    ("[1080P scaled ISP mode]", pipeline_1080p)
]

for name, pipeline in pipelines:
    print(f"\nTrying pipeline: {name}")
    print(f"   [pipeline]: {pipeline}")

    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)

    if cap.isOpened():
        print("   [+] ISP engine started successfully!")
        print("   [+] Warming up (waiting 2 s for AE/AWB to settle)...")
        # Discard first 15 frames to let hardware ISP calibrate exposure and white balance
        for _ in range(15):
            cap.read()
            time.sleep(0.1)

        ret, frame = cap.read()
        if ret:
            h, w = frame.shape[:2]
            print(f"\nFrame captured! Actual resolution: {w}x{h}")
            cv2.imwrite("final_victory.jpg", frame)
            print("Saved as final_victory.jpg")
            cap.release()

            print("\nNext step: copy the successful pipeline string into ai_pet_core.py")
            print("   and replace cv2.VideoCapture(1) with the GStreamer pipeline.")
            exit(0)
        else:
            print("   Pipeline opened but frame is all black.")
        cap.release()
    else:
        print("   Pipeline rejected.")

print("\nIf nothing worked, reboot the board (sudo reboot) to activate the newly installed ISP library, then retry.")
