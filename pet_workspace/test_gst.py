import cv2
import time

print("Waking up camera via GStreamer pipeline with forced format negotiation...")

# Strategy 1: force 1080P NV12 (best mode for AI frame rate)
pipeline_1080p = (
    "v4l2src device=/dev/video1 ! "
    "video/x-raw,format=NV12,width=1920,height=1080 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

# Strategy 2: force native 4K NV12 (IMX415 native resolution)
pipeline_4k = (
    "v4l2src device=/dev/video1 ! "
    "video/x-raw,format=NV12,width=3840,height=2160 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

# Strategy 3: try video0 (Allwinner sometimes puts the downscaled stream on video0)
pipeline_video0 = (
    "v4l2src device=/dev/video0 ! "
    "video/x-raw,format=NV12,width=1920,height=1080 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

pipelines = [
    ("[1080P mode - video1]", pipeline_1080p),
    ("[4K native mode - video1]", pipeline_4k),
    ("[1080P mode - video0]", pipeline_video0)
]

success = False

for pipe_name, pipeline in pipelines:
    print(f"\nTrying pipeline: {pipe_name} ...")
    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)

    if cap.isOpened():
        print("   [+] Pipeline opened! Warming up ISP auto-exposure...")
        # Discard first 15 frames to let ISP auto-exposure (AE) stabilise
        for _ in range(15):
            cap.read()
            time.sleep(0.05)

        ret, frame = cap.read()
        if ret:
            h, w = frame.shape[:2]
            print(f"   Frame captured successfully! Resolution: {w}x{h}")
            filename = f"success_gst_{w}x{h}.jpg"
            cv2.imwrite(filename, frame)
            print(f"   Saved as {filename}")
            success = True
            cap.release()
            break
        else:
            print("   Pipeline opened but no frame received.")
        cap.release()
    else:
        print("   Pipeline negotiation failed — rejected by driver.")

if not success:
    print("\nAll standard resolutions were rejected. Check ISP library installation.")
else:
    print("\nSuccess! Copy the working pipeline string into your MediaPipe core script.")
