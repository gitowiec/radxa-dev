import cv2

print("Scanning for available camera nodes...")

# Iterate over video nodes present on this board: 0, 1, 4, 5
for i in [0, 1, 4, 5]:
    print(f"\nTrying camera index: {i} (/dev/video{i})...")

    cap = cv2.VideoCapture(i)

    if cap.isOpened():
        print(f"   [+] Node {i} opened! Attempting to read a frame...")
        # Discard a few frames to let the camera adapt to light conditions
        for _ in range(5):
            cap.read()

        ret, frame = cap.read()
        if ret:
            print(f"   Success! Node {i} produced a frame.")
            print(f"   Resolution: {frame.shape[1]}x{frame.shape[0]}")
            cv2.imwrite(f"success_cam_{i}.jpg", frame)
            print(f"   Saved test image: success_cam_{i}.jpg")
            cap.release()

            print(f"\nResult: set cam_id to {i} in ai_pet_core.py")
            exit(0)
        else:
            print(f"   Node {i} opened but produced no frame (may be an ISP sub-node with no active stream).")

        cap.release()
    else:
        print(f"   Node {i}: access denied or open failed.")

print("\nScan complete — no node produced a usable frame.")
print("Check: 1. Did you reboot after enabling the camera overlay in rsetup? "
      "2. Is the camera FPC ribbon inserted the right way?")
