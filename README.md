# Radxa Cubie A7Z (A733) NPU Development Guide

> **"Skip RKNN — use VIPLite!"**
> This project documents the complete workflow for enabling the NPU, building the toolchain, and running AI inference on the Radxa Cubie A7Z (Allwinner A733) SBC.

![Platform](https://img.shields.io/badge/Platform-Radxa_Cubie_A7Z-green)
![SoC](https://img.shields.io/badge/SoC-Allwinner_A733-blue)
![NPU](https://img.shields.io/badge/NPU-VeriSilicon_VIPLite-orange)
![Status](https://img.shields.io/badge/Status-Verified-success)

## Project Overview

Many developers assume all Radxa boards use Rockchip silicon and mistakenly try to install RKNN.
**Cubie A7Z is different.** It is based on the Allwinner A733 SoC and uses a VeriSilicon (Vivante) NPU IP core.

This project provides a step-by-step path from **environment setup** → **toolchain build** → **model conversion** → **on-board inference**.

## Hardware Specs

- **Board**: Radxa Cubie A7Z
- **SoC**: Allwinner A733 (2× Cortex-A76 + 6× Cortex-A55)
- **NPU**: VeriSilicon VIPLite — 3 TOPS
- **Driver node**: `/dev/vipcore` (not `/dev/galcore` or `/dev/rknpu`)

---

## Quick Start (on the board)

### 1. Verify the NPU is alive

Run this on the board terminal and confirm the driver is loaded:

```bash
ls -l /dev/vipcore
# Expected output: crw-rw-rw- 1 root root ...
```

### 2. Get the SDK and build `vpm_run`

Official pre-built binaries are often unavailable via broken links — compile on the board instead.

```bash
# 1. Clone the official AI SDK
git clone https://github.com/ZIFENG278/ai-sdk.git
# or: git clone https://github.com/radxa-edge/ai-sdk.git

# 2. Enter the source directory
cd ai-sdk/examples/vpm_run

# 3. Build (critical: specify the A733 platform)
make AI_SDK_PLATFORM=a733 NPU_SW_VERSION=v2.0

# 4. Confirm the binary was created
ls -l vpm_run
```

### 3. Set the library path

The tool needs to find the NPU runtime library:

```bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
# Add this line to ~/.bashrc for a permanent setup
```

---

## Hello World: Run LeNet

The fastest way to verify the NPU is to run the bundled handwritten-digit recognition demo.

### 1. Prepare files

```bash
# Assuming you are inside ai-sdk/examples/vpm_run
cp ../../lenet/model/v3/lenet.nb .
cp ../../lenet/input_data/lenet.dat .
```

### 2. Create the config file (`sample.txt`)

`vpm_run` reads a text config that specifies the model and input:

```bash
cat > sample_lenet.txt <<EOF
[network]
./lenet.nb
[input]
./lenet.dat
EOF
```

### 3. Run inference

```bash
./vpm_run -s sample_lenet.txt -l 1 --show_top5 1 -b 0
```

### 4. Expected output

```text
init vip lite, driver version=...
vip lite init OK.
...
run time for this network 0: 222 us.   <-- blazing fast!
profile inference time=77us
******* nb TOP5 ********
 --- Top5 ---
  0: 1.000000    <-- digit recognised correctly!
```

---

## Model Conversion (on PC)

To run your own models (YOLO, ResNet, etc.) on the board, use the **Acuity Toolkit** on a Windows/Linux PC to convert `.onnx` files to the `.nb` format.

### Recommended workflow (Windows + Docker)

1. **Prepare the environment**: install Docker Desktop.
2. **Get the image**: download the Allwinner NPU development image (~7 GB).
   - *The image is large and private; download the offline `.tar` from the Radxa website and load it with `docker load`.*
3. **Start the container**:
   ```powershell
   docker run -it -v D:\MyModels:/workspace radxa/acuity-toolkit /bin/bash
   ```
4. **Convert the model**: use `pegasus` or `convert_tool` inside the container (see official docs).

---

## Troubleshooting

| Symptom | Root cause | Fix |
| :--- | :--- | :--- |
| **`vpm_run: Is a directory`** | You ran the source directory as a program | `cd` into it and run `make ...` to build the binary |
| **`wget 404 Not Found`** | Official pre-built link is broken | Build from source (see Quick Start above) |
| **`error while loading shared libraries`** | `libNBGlinker.so` not found | Check `LD_LIBRARY_PATH` is set correctly |
| **Want to install `python3-rknnlite2`** | **Wrong direction!** | This is an Allwinner chip, not Rockchip. Do **not** install RKNN. |
| **Docker pull fails** | Registry private or login required | Download the offline SDK package and import with `docker load -i` |

## References

- [Radxa Cubie A7Z Official Docs](https://docs.radxa.com/cubie/a7z)
- [AI-SDK Repository](https://github.com/radxa-edge/ai-sdk)

---

## Claude Analysis

> Structural analysis of the repository performed by Claude (Sonnet 4.6) at the start of the session.

### Repository Purpose

This is a **personal development log and tooling repository** for the Radxa Cubie A7Z single-board computer. It is not a library or application — it is a collection of experiments, debugging notes, scripts, and documentation accumulated during hands-on hardware bring-up. The primary topics are:

1. Running neural network inference on the on-board VeriSilicon VIPLite NPU
2. Getting the IMX415 camera working through the Allwinner ISP pipeline
3. Controlling a robot dog via serial port while reacting to camera-detected gestures

### Repository Structure

```
radxa-dev/
├── README.md                          # Project overview (this file)
├── npu_test/                          # NPU development area
│   ├── board_checkup.sh               # Interactive board health-check script
│   ├── A7Z_hardware_reference.md      # Complete hardware identity card
│   ├── A7Z_NPU_guide.md               # Beginner NPU guide (analogies, workflow)
│   ├── A7Z_NPU_complete_manual.md     # Full vpm_run reference + 4 model examples
│   ├── A7Z_board_health_commands.md   # Command quick-reference for monitoring
│   └── ai-sdk/                        # Allwinner AI SDK (vendored)
│       ├── examples/
│       │   ├── vpm_run/               # Generic NPU runner (build with make)
│       │   ├── lenet/                 # LeNet digit recognition example
│       │   ├── resnet50/              # ResNet50 classification example
│       │   ├── multi_thread/          # Multi-thread inference example
│       │   └── libawnn_viplite/       # High-level C wrapper around VIPLite SDK
│       └── viplite-tina/lib/          # Pre-built NPU runtime shared libraries
│           └── aarch64-none-linux-gnu/
│               └── v2.0/              # ← correct version for A733/A7Z
└── pet_workspace/                     # Camera + AI pet project area
    ├── ai_pet_core.py                 # Main loop: camera → MediaPipe → serial
    ├── radxa_a7z_camera_mediapipe_guide.md  # Step-by-step camera setup guide
    ├── lessons_learned.txt            # Debugging journal (critical reading)
    ├── scan_cam.py                    # Probe /dev/video0,1,4,5 for live nodes
    ├── test_cam_formats.py            # Test format/resolution combinations
    ├── test_gst.py                    # GStreamer pipeline strategy tests
    ├── test_master.py                 # ISP pipeline tests (4K + 1080P)
    ├── test_final.py                  # Final working capture test
    ├── test_dog.py                    # Serial commands to robot dog (basic)
    ├── test_dog2.py                   # Serial commands to robot dog (full loop)
    ├── test_simple.py                 # Minimal sanity check
    └── final_test.jpg                 # Captured reference frame
```

### Key Technical Findings

#### NPU Stack (npu_test/)

The A7Z uses **VeriSilicon VIPLite**, not Rockchip RKNN — a distinction that trips up most developers approaching this board. The correct toolchain is:

| Stage | Tool | Location |
|---|---|---|
| Model conversion (PC) | ACUITY Toolkit (Docker) | Windows/Linux PC |
| On-board inference | `vpm_run` | `ai-sdk/examples/vpm_run/` |
| Runtime libraries | `libNBGlinker.so`, `libVIPhal.so` | `viplite-tina/lib/.../v2.0/` |
| High-level C API | `awnn_lib` | `ai-sdk/examples/libawnn_viplite/` |

The `awnn_lib` wrapper provides a clean 8-function C API (`awnn_init`, `awnn_create`, `awnn_set_input_buffers`, `awnn_run`, `awnn_get_output_buffers`, `awnn_destroy`, `awnn_uninit`, `awnn_dump_io`) on top of the raw VIPLite SDK.

Benchmarked inference times on the A7Z NPU (3 TOPS):

| Model | Input | Time |
|---|---|---|
| LeNet | 28×28 | 0.13 ms |
| ResNet50 | 224×224 | 7.5 ms |
| YOLOv5s | 640×640 | 26 ms |
| YOLACT | 550×550 | 100 ms |

#### Camera Stack (pet_workspace/)

The camera pipeline has two mandatory closed-source components that are not obvious from the standard Linux documentation:

1. **`libAWIspApi.so`** — Allwinner ISP firmware library, installed via `sudo apt install libawispapi-isp-602-arm64`. Without it, GStreamer reports `no element "v4l2src"` (a misleading error — the real cause is the missing `.so`).
2. **Allwinner-patched `libgstvideo4linux2.so`** — a custom GStreamer v4l2src plugin that accepts the `en-awisp=1` and `en-largemode=1` properties for ISP initialisation.

OpenCV must be installed via `apt` (`python3-opencv`), **not** via PyPI — PyPI `opencv-python` bundles its own GStreamer and cannot see the vendor plugins.

The working GStreamer pipeline:
```
v4l2src device=/dev/video1 en-awisp=1 en-largemode=1 !
video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 !
videoconvert ! video/x-raw,format=BGR !
appsink drop=true sync=false
```

#### AI Pet Application (ai_pet_core.py)

The main application captures 1080P frames from the ISP, downscales to 640×360 before passing to MediaPipe FaceMesh (CPU-only, ~4 FPS), detects smiles via the mouth-corner aspect ratio, and sends serial commands to a robot dog over `/dev/ttyAS0`.

### What Is Documented vs. What Is Missing

| Area | Status |
|---|---|
| NPU driver verification | ✅ Fully documented |
| Building `vpm_run` | ✅ Fully documented |
| LeNet / ResNet50 inference | ✅ Working examples with configs |
| YOLOv5 / YOLACT inference | ✅ Documented, post-processing left to the user |
| Camera ISP bring-up | ✅ Fully documented including all pitfalls |
| MediaPipe face detection | ✅ Working, ~4 FPS CPU-bound |
| NPU-accelerated camera inference | ❌ Not yet implemented (next logical step) |
| ACUITY model conversion | ✅ Workflow documented, requires offline Docker image |
| Custom model training | ❌ Out of scope; only conversion and inference covered |

### Most Important File to Read First

**`pet_workspace/lessons_learned.txt`** — a raw debugging journal that documents every dead end and the exact fix. Reading it saves hours of troubleshooting the same ISP/GStreamer/OpenCV/NumPy compatibility issues.
