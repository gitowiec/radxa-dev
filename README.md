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
