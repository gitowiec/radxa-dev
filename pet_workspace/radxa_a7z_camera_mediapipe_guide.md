# Radxa Cubie A7Z + IMX415 Camera + MediaPipe — Complete Setup Guide

> **Target environment**: Radxa Cubie A7Z (Allwinner A733 SoC), Radxa Camera 4K (IMX415 sensor), Debian Bullseye, SSH remote development
> **Goal**: Read live camera frames via Python + MediaPipe over SSH without a monitor and run real-time AI inference
> **Source**: Compiled from real debugging sessions, covering every hidden pitfall

---

## Background: Why is the camera so hard to get working on this board?

On a regular x86 PC or Raspberry Pi, you plug in a USB webcam, call `cv2.VideoCapture(0)`, and it works. The Allwinner SoC architecture is completely different:

```
IMX415 sensor
    ↓ MIPI CSI bus
Allwinner VIN driver (vin_v4l2 kernel module)
    ↓
Allwinner ISP hardware (Image Signal Processor — closed-source)
    ↓  ← must be driven by the closed-source libAWIspApi.so
/dev/video1 (outputs processed NV12 frames)
    ↓
GStreamer (Allwinner-patched v4l2src plugin)
    ↓
Python OpenCV (must be the vendor-compiled build, NOT the PyPI generic build)
```

**The core problem**: the entire stack contains two "closed-source black boxes" — the ISP firmware library and the patched GStreamer plugin. Any generic tool (standard OpenCV, standard GStreamer) is unaware of this chain and cannot make it work.

---

## Step 1: Hardware Connection and System Configuration

### 1.1 Physical camera connection

Insert the Radxa Camera 4K FPC ribbon into the board's MIPI CSI connector.
**Mind the ribbon orientation**: the gold contacts face a specific direction as marked on the connector. Inserting it backwards leaves the device node present but produces no data.

### 1.2 Enable the camera device-tree overlay (mandatory)

```bash
sudo rsetup
```

Navigate to `Overlays` → `Manage overlays`, check `Enable Radxa Camera 4K`, save, then **reboot** (required):

```bash
sudo reboot
```

**Why a reboot is required**: Device Tree Overlays are hardware-description files loaded at boot time. The kernel only re-initialises the pins and MIPI bus on the next startup.

### 1.3 Verify the driver loaded

After rebooting and re-connecting via SSH:

```bash
dmesg | grep -i imx415
```

**Expected output** (sensor driver loaded successfully):
```
[    x.xxxxxx] imx415_mipi: ...
```

If there is no output, the device tree did not take effect — re-check the rsetup configuration and reboot again.

```bash
ls -l /dev/video*
```

**Expected output**:
```
crw-rw----+ 1 root video 81, 0 ... /dev/video0
crw-rw----+ 1 root video 81, 1 ... /dev/video1
crw-rw----+ 1 root video 81, 2 ... /dev/video4
crw-rw----+ 1 root video 81, 3 ... /dev/video5
```

On Allwinner SoCs, `/dev/video1` is the primary ISP output node (YUV format, suitable for AI). `/dev/video0` is the ISP's secondary output; `video4/5` are typically the raw sensor nodes.

---

## Step 2: Install System-Level Dependencies

### 2.1 Install the Allwinner ISP closed-source firmware library (the most critical step)

This is the most hidden problem in the entire process. The Allwinner-patched GStreamer v4l2src plugin dynamically loads `libAWIspApi.so` at runtime. If this library is absent, GStreamer reports:

```
Failed to load plugin 'libgstvideo4linux2.so': libAWIspApi.so: cannot open shared object file
WARNING: erroneous pipeline: no element "v4l2src"
```

Note: the error says `no element "v4l2src"`, but the real cause is the missing low-level library — this is a misleading error message.

**Find the correct package name**:

```bash
sudo apt install apt-file -y
sudo apt-file update
apt-file search libAWIspApi.so
```

**Expected output**:
```
libAWIspApi-isp-601-arm64: /usr/lib/aarch64-linux-gnu/libAWIspApi.so
libAWIspApi-isp-602-arm64: /usr/lib/aarch64-linux-gnu/libAWIspApi.so
```

601 and 602 correspond to different Allwinner ISP hardware generations. The A733 chip uses ISP602.

**Install** (note: Debian package names are all lowercase):

```bash
sudo apt install libawispapi-isp-602-arm64 -y
```

**Why not install both**: 601 and 602 both install to the same path and will conflict.

### 2.2 Install system-level OpenCV and GStreamer

```bash
sudo apt update
sudo apt install \
  python3-opencv \
  python3-gst-1.0 \
  gstreamer1.0-tools \
  gstreamer1.0-plugins-good \
  gstreamer1.0-plugins-bad \
  gstreamer1.0-plugins-ugly \
  v4l-utils \
  -y
```

**Why use apt-installed OpenCV and not pip**: PyPI `opencv-python` is compiled for a generic x86/ARM environment and bundles its own standard GStreamer runtime — it **cannot see** the Radxa/Allwinner custom GStreamer plugins. The `python3-opencv` package from the Radxa apt repository links against the correct system GStreamer.

### 2.3 Refresh the dynamic library cache

```bash
sudo ldconfig
```

### 2.4 Clear the GStreamer plugin blacklist cache

GStreamer records plugins that failed to load in a blacklist cache. Even after installing the missing library, GStreamer will still skip the plugin until the cache is cleared.

```bash
rm -rf ~/.cache/gstreamer-1.0/
```

---

## Step 3: Low-Level Verification (before writing any Python)

Verify the stack with native tools first — this avoids mistaking a driver-level problem for a code bug.

### 3.1 Verify GStreamer can see v4l2src

```bash
gst-inspect-1.0 v4l2src 2>&1 | head -5
```

**Expected output** (content present = plugin is OK):
```
Factory Details:
  Rank                     primary (256)
  Long-name                Video (video4linux2) Source
```

If it still says `No such element or plugin 'v4l2src'`, the ISP library or GStreamer cache issue is not resolved.

### 3.2 Test frame capture with gst-launch (no monitor required)

`fakesink` is GStreamer's "black hole" — it receives data but discards it, which is perfect for headless SSH verification.

```bash
gst-launch-1.0 v4l2src device=/dev/video1 en-awisp=1 en-largemode=1 ! \
  video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 ! \
  fakesink
```

**Parameter notes**:
- `en-awisp=1`: tells the Allwinner-patched v4l2src to activate the Allwinner ISP
- `en-largemode=1`: enables the ISP's large-resolution mode, allowing 4K→1080P hardware downscaling
- `fakesink`: discard frames without displaying (no display server available in SSH)

**Expected output** (pipeline running continuously = success):
```
Setting pipeline to PLAYING ...
[ISP]>>>>>>>>>>>>>>>>>>>> ISP VERSION INFO <<<<<<<<<<<<<<<<<<<
IPCORE: ISP602
[ISP]find imx415_mipi_3840_2160_30_0 [imx415_mipi_3840_2160_isp_cfg] isp config
```

Press `Ctrl+C` to stop. The presence of `IPCORE: ISP602` confirms the hardware ISP has taken control of the camera.

The `[ISP_WARN]` and `[ISP_ERR]` log lines (e.g. unable to save bin files, temperature read failures) are routine noise from the Allwinner ISP firmware — **they do not affect output** and can be ignored.

---

## Step 4: Set Up the Python Development Environment

### 4.1 Install uv (modern Python package manager)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

### 4.2 Create a virtual environment

The critical flag is `--system-site-packages`: it allows the venv to access the system-installed `python3-opencv` (the apt version with correct GStreamer support).

```bash
mkdir ~/my_project && cd ~/my_project
uv venv --system-site-packages
source .venv/bin/activate
```

### 4.3 Install AI inference dependencies

**Install only mediapipe and pyserial — do NOT install opencv-python**:

```bash
export UV_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"  # mirror (optional)
uv pip install mediapipe pyserial "numpy<2"
```

**Why pin `numpy<2`**: the system `python3-opencv 4.5.1` was compiled against the NumPy 1.x ABI. Upgrading NumPy to 2.0 causes `_ARRAY_API not found` on import.

**Why not install opencv-python**: if installed, the PyPI version overrides the system `cv2`, breaking the GStreamer pipeline.

### 4.4 Verify OpenCV origin and GStreamer support

```bash
python3 -c "import cv2; print(cv2.__version__, cv2.__file__)"
# Expected: 4.5.1  /usr/lib/python3/dist-packages/cv2.cpython-39-aarch64-linux-gnu.so
# Path must be /usr/lib/..., NOT .venv/...

python3 -c "import cv2; print('GStreamer support:', 'GStreamer' in cv2.getBuildInformation())"
# Expected: GStreamer support: True
```

---

## Step 5: Python Camera Test

```python
# test_camera.py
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
    for _ in range(10):  # discard first 10 frames while ISP auto-exposure settles
        cap.read()
    ret, frame = cap.read()
    if ret:
        cv2.imwrite("test.jpg", frame)
        print(f"Frame captured! Resolution: {frame.shape[1]}x{frame.shape[0]}")
    cap.release()
```

```bash
python3 test_camera.py
```

Copy `test.jpg` to your local machine via SCP or VSCode Remote-SSH to view it.

---

## Step 6: Integrate MediaPipe for AI Inference

```python
# ai_core.py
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

def detect_smile(landmarks):
    """Detect a smile using the mouth corner-to-height aspect ratio."""
    def dist(a, b):
        return math.hypot(a.x - b.x, a.y - b.y)
    mouth_width = dist(landmarks[61], landmarks[291])
    mouth_height = dist(landmarks[13], landmarks[14])
    return (mouth_width / (mouth_height + 1e-6)) > 2.5

def main():
    pipeline = (
        "v4l2src device=/dev/video1 en-awisp=1 en-largemode=1 ! "
        "video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 ! "
        "videoconvert ! video/x-raw,format=BGR ! "
        "appsink drop=true sync=false"
    )

    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        print("Failed to open pipeline")
        return

    print("Camera running, starting inference...\n")
    fps_start = time.time()
    fps_counter = 0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            # Downscale to 640x360 before passing to MediaPipe — saves significant CPU
            # (MediaPipe's internal model input is small; sending 1080p is wasteful)
            small = cv2.resize(frame, (640, 360))
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb)

            if results.multi_face_landmarks:
                state = "Smiling 😄" if detect_smile(
                    results.multi_face_landmarks[0].landmark
                ) else "Neutral 😐"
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
```

```bash
python3 ai_core.py
```

Point the camera at your face — the terminal prints FPS and expression state every second.

---

## Common Errors Reference

| Error message | Cause | Fix |
|---|---|---|
| `no element "v4l2src"` | `libAWIspApi.so` missing | `sudo apt install libawispapi-isp-602-arm64 -y` |
| `no property "en-awisp"` | Running standard GStreamer, not Allwinner-patched version | Check plugin origin; reinstall `gstreamer1.0-plugins-good` from Radxa repo |
| `VIDIOC_REQBUFS returned -1 (Invalid argument)` | ISP library missing; kernel cannot allocate buffers | Install the ISP library (same as above) |
| `select() timeout` | Direct V4L2 call without ISP init | Must use GStreamer pipeline — `cv2.VideoCapture(1, cv2.CAP_V4L2)` will not work |
| `_ARRAY_API not found` | NumPy 2.x incompatible with old OpenCV | `uv pip install "numpy<2"` |
| `GStreamer support: False` | PyPI opencv-python overrides system cv2 in the venv | `uv pip uninstall opencv-python opencv-contrib-python` |
| Strange colours (purple tint / green stripes) | NV12 output stride mismatch in videoconvert | Add `videoscale` to the pipeline or set `pixel-aspect-ratio` |
| FPS only 4–5 | Normal — CPU-only FaceMesh bottleneck | Reduce input resolution to 640x360 (already done in the code above) |

---

## Key Concepts

### Why `cv2.VideoCapture(1)` doesn't work directly

The Allwinner VIN driver requires the ISP library to control exposure, white balance, and other parameters. Without ISP initialisation, even though the device node exists, the `VIDIOC_REQBUFS` ioctl (request buffer) is rejected by the kernel with `Invalid argument`. Only the Allwinner-patched GStreamer v4l2src (which calls the ISP API internally) can correctly initialise the hardware.

### Why PyPI opencv-python doesn't work

PyPI OpenCV bundles its own GStreamer plugin set (generic build) and prefers its embedded plugins at runtime. The Allwinner-patched `libgstvideo4linux2.so` in the system GStreamer is completely invisible to the PyPI build.

### Why test with gst-launch before Python

`gst-launch` uses the system GStreamer directly, eliminating the Python/OpenCV layer as a variable. If `gst-launch` works but Python doesn't, the problem is in OpenCV's GStreamer backend. If `gst-launch` itself fails, the problem is in the system GStreamer layer — unrelated to Python. This layered debugging approach is standard practice in embedded development.

---

## Next Steps

- **Serial communication**: send commands to an STM32 via `pyserial` when a specific expression is detected
- **Frame rate optimisation**: reduce input resolution to `640x480` for 8–10 FPS
- **NPU acceleration**: convert models to `.nb` format using the Allwinner NPU SDK and run inference on the VeriSilicon NPU
- **Colour correction**: NV12 stride alignment issues can be fixed by adding `videoscale` to the GStreamer pipeline
