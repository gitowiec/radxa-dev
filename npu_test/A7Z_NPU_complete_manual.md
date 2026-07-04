# Radxa Cubie A7Z NPU Complete Reference Manual

> 📘 **From beginner to advanced — all examples and practical techniques**

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [NPU Tool Reference](#npu-tool-reference)
3. [Model Examples](#model-examples)
4. [Practical Tips](#practical-tips)
5. [FAQ](#faq)
6. [Developing a Custom Model from Scratch](#developing-a-custom-model-from-scratch)

---

## Quick Start

### Environment check (5 seconds)

```bash
# Check NPU device
ls -l /dev/vipcore
# ✅ Expected: crw-rw-rw- 1 root root 199, 0 ... /dev/vipcore

# Check driver
lsmod | grep vipcore
# ✅ Expected: vipcore 249856 0

# Check frequency
cat /sys/class/devfreq/3600000.npu/cur_freq
# ✅ Expected: 1008000000 (1008 MHz)
```

**If all three pass, your NPU is ready.** ✅

---

## NPU Tool Reference

### Tool Overview

| Tool | Purpose | Runs on | Description |
|---|---|---|---|
| **vpm_run** | Run NBG model inference | A7Z board | NPU inference runner |
| **prepare_input.py** | Image → .dat conversion | A7Z board | Pre-processing helper |
| **NBinfo** | View NBG model info | Windows PC | Model inspector |
| **ACUITY** | ONNX → NBG conversion | Windows PC (Docker) | Model converter |

---

### Tool 1: vpm_run (NPU Inference Runner)

#### Basic syntax

```bash
vpm_run -s <config.txt> -l <iterations> [options]
```

#### Parameters

| Flag | Description | Default | Example |
|---|---|---|---|
| `-s sample.txt` | Config file (required) | — | `-s sample.txt` |
| `-l 10` | Iterations (for benchmarking) | 1 | `-l 100` |
| `-d 0` | Device index | 0 | `-d 0` |
| `-b 0/1` | Skip post-processing | 1 (skip) | `-b 0` (show results) |
| `--show_top5 1` | Print top-5 classification results | 0 | `--show_top5 1` |
| `-t 5000` | Timeout in milliseconds | 0 (none) | `-t 5000` |
| `--save_txt 1` | Save output as text | 0 | `--save_txt 1` |

#### Config file format

```ini
[network]
./model.nb
[input]
./input.dat
[golden]
./expected_output.dat   # optional: for output validation
[output]
./actual_output.dat     # optional: save raw output
```

#### Common command templates

```bash
# Set library path (add to ~/.bashrc for a permanent setup)
export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/

cd ~/npu_test/ai-sdk/examples/vpm_run

# Quick test (no result display)
./vpm_run -s sample.txt -l 1 -b 1

# Full test (show top-5 results)
./vpm_run -s sample.txt -l 1 -b 0 --show_top5 1

# Performance benchmark (100 iterations)
./vpm_run -s sample.txt -l 100 -b 1
```

---

### Tool 2: prepare_input.py (Image Pre-processor)

#### Purpose

Converts JPG/PNG images into the binary `.dat` format that vpm_run expects.

#### Install dependency

```bash
pip3 install Pillow --user
```

#### Usage

```bash
# Syntax
python3 prepare_input.py <input_image> <output_file> <width> <height>

# ResNet50 (224×224)
python3 prepare_input.py dog.jpg resnet50_dog.dat 224 224

# YOLOv5 (640×640)
python3 prepare_input.py image.jpg yolov5_input.dat 640 640

# YOLACT (550×550)
python3 prepare_input.py image.jpg yolact_input.dat 550 550
```

#### Output format

- **Layout**: CHW (channel-first)
- **Data type**: float32
- **Value range**: [0, 1] (normalised)
- **File size**: width × height × 3 channels × 4 bytes

---

### Tool 3: NBinfo (Model Inspector — PC only)

#### Purpose

Inspect NBG model details: input/output dimensions, quantisation parameters, etc.

#### Location

```
ai-sdk/tools/nbinfo   # x86-64 binary for PC use
```

#### Usage (Windows PowerShell)

```powershell
.\nbinfo model.nb

# Example output:
# ============================================================
# Network Binary Graph Information
# ============================================================
# Network Name: resnet50
# Input  0: name=input, dim=1 3 224 224, format=INT8
# Output 0: name=output, dim=1 1000 1 1, format=INT8
# ...
```

---

## Model Examples

### Example 1: LeNet — Handwritten Digit Recognition

**Use case**: Classify handwritten digits 0–9

**Model details:**
- Input: 28×28 greyscale image
- Output: 10 class probabilities
- Model size: 434 KB
- Inference time: **126 µs (0.126 ms)** ⚡

```bash
cd ~/npu_test/ai-sdk/examples/vpm_run
export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
./vpm_run -s sample_lenet.txt -l 1 --show_top5 1 -b 0
```

**Config (`sample_lenet.txt`):**
```ini
[network]
./lenet.nb
[input]
./lenet.dat
```

**Expected output:**
```
******* nb TOP5 ********
 --- Top5 ---
  0: 1.000000   ← digit "0" with 100% confidence
  1: 0.000000
  2: 0.000000
  3: 0.000000
  4: 0.000000
```

---

### Example 2: ResNet50 — Image Classification

**Use case**: ImageNet 1000-class classification (cats, dogs, cars, etc.)

**Model details:**
- Input: 224×224×3 RGB
- Output: 1000 class probabilities
- Model size: 17 MB
- Inference time: **7.5 ms**

```bash
cd ~/npu_test/ai-sdk/examples/vpm_run
export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
./vpm_run -s sample_resnet50.txt -l 1 --show_top5 1 -b 0
```

**Pre-process input:**
```bash
python3 prepare_input.py dog.jpg resnet50_dog.dat 224 224
```

**Config (`sample_resnet50.txt`):**
```ini
[network]
./resnet50.nb
[input]
./resnet50_dog.dat
```

**Expected output:**
```
******* nb TOP5 ********
 --- Top5 ---
904: 9.205137
556: 6.315933
 78: 5.644026
301: 5.039309
307: 4.837736
```

Look up class IDs at https://gist.github.com/yrevar/942d3a0ac0959a57c8840361ad77f3b

---

### Example 3: YOLOv5 — Object Detection

**Use case**: Detect multiple objects in an image (bounding boxes + class labels)

**Model details:**
- Input: 640×640×3 RGB
- Output: 3 detection heads (multi-scale)
- Model size: 4.9 MB
- Inference time: **26 ms**

```bash
cd ~/npu_test/ai-sdk/examples/vpm_run
export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
./vpm_run -s sample_yolov5.txt -l 1 -b 1
```

**Pre-process input:**
```bash
python3 prepare_input.py image.jpg yolov5_dog.dat 640 640
```

**Config (`sample_yolov5.txt`):**
```ini
[network]
./yolov5.nb
[input]
./yolov5_dog.dat
```

**Output format** (requires post-processing):
- Head 1: 85×40×40 (small objects)
- Head 2: 85×20×20 (medium objects)
- Head 3: 85×10×10 (large objects)
- Each of the 85 values: [x, y, w, h, confidence, 80 class probabilities]

---

### Example 4: YOLACT — Instance Segmentation

**Use case**: Detect objects and generate precise pixel-level masks

**Model details:**
- Input: 550×550×3 RGB
- Output: bounding boxes + segmentation masks
- Model size: 25 MB
- Inference time: **100 ms**

```bash
cd ~/npu_test/ai-sdk/examples/vpm_run
export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
./vpm_run -s sample_yolact.txt -l 1 -b 1
```

**Pre-process input:**
```bash
python3 prepare_input.py image.jpg yolact_dog.dat 550 550
```

**Config (`sample_yolact.txt`):**
```ini
[network]
./yolact.nb
[input]
./yolact_dog.dat
```

**Output:**
- Output 0: detection boxes (4×19248)
- Output 1: segmentation masks (32×138×138)

---

## Model Performance Comparison

| Model | Task | Input | Size | Inference time | Use case |
|---|---|---|---|---|---|
| **LeNet** | Digit recognition | 28×28 | 434 KB | **0.13 ms** | OCR, digit input |
| **ResNet50** | Image classification | 224×224 | 17 MB | **7.5 ms** | General classification |
| **YOLOv5** | Object detection | 640×640 | 4.9 MB | **26 ms** | Real-time detection |
| **YOLACT** | Instance segmentation | 550×550 | 25 MB | **100 ms** | Precise segmentation |

```bash
# Benchmark: average over 100 iterations
./vpm_run -s sample.txt -l 100 -b 1
```

---

## Practical Tips

### Tip 1: One-shot test script

Create `test_all.sh`:

```bash
#!/bin/bash
export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
cd ~/npu_test/ai-sdk/examples/vpm_run

echo "========================================="
echo "NPU Model Performance Benchmark"
echo "========================================="

echo "1. LeNet — digit recognition"
./vpm_run -s sample_lenet.txt -l 10 -b 1 | grep "profile inference time"

echo "2. ResNet50 — image classification"
./vpm_run -s sample_resnet50.txt -l 10 -b 1 | grep "profile inference time"

echo "3. YOLOv5 — object detection"
./vpm_run -s sample_yolov5.txt -l 10 -b 1 | grep "profile inference time"

echo "4. YOLACT — instance segmentation"
./vpm_run -s sample_yolact.txt -l 10 -b 1 | grep "profile inference time"

echo "========================================="
echo "Done!"
echo "========================================="
```

```bash
chmod +x test_all.sh
./test_all.sh
```

### Tip 2: Batch image pre-processing

```bash
#!/bin/bash
# batch_prepare.sh
for img in *.jpg; do
    name="${img%.jpg}"
    echo "Processing: $img"
    python3 prepare_input.py "$img" "${name}.dat" 224 224
done
```

### Tip 3: Permanent environment setup

```bash
# Add to ~/.bashrc
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
alias vpm_run='/home/radxa/npu_test/ai-sdk/examples/vpm_run/vpm_run'

source ~/.bashrc
# Then just:
vpm_run -s sample.txt -l 1
```

### Tip 4: Inspect model dimensions (debugging)

```bash
./vpm_run -s sample.txt -l 1 -b 1 2>&1 | grep -E "input|ouput"
# Example output:
# input 0 dim 224 224 3 1, data_format=2, quant_format=2
# ouput 0 dim 1000 1 0 0, data_format=2
```

---

## FAQ

### Q1: Shared library not found

**Symptom:**
```
error while loading shared libraries: libNBGlinker.so
```

**Fix:**
```bash
# Temporary
export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/

# Permanent (recommended)
echo 'export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/' >> ~/.bashrc
source ~/.bashrc
```

### Q2: Model file not found

**Symptom:**
```
Checking file ./model.nb failed.
```

**Fix:**
```bash
ls -la *.nb
cat sample.txt      # verify the path in the config file
```

### Q3: Input data read error

**Symptom:**
```
read input failed
```

**Fix:**
```bash
# Re-generate the input
python3 prepare_input.py input.jpg input.dat 224 224

# Verify file size
ls -lh input.dat
# Should be: 224 × 224 × 3 × 4 = 602,112 bytes
```

### Q4: Inference output is all negative / garbage

**Cause**: Pre-processing does not match the normalisation the model was trained with.

**Fix:**
- Check whether values are divided by 255
- Check channel order (RGB vs BGR)
- Verify the input dimensions match the model

### Q5: Can I use a PyTorch/TensorFlow model directly?

**No — it must be converted first.**

```
PyTorch (.pth) → ONNX (.onnx) → NBG (.nb) → vpm_run
   Training        Export        ACUITY convert   Inference
```

See the next section for the full workflow.

---

## Developing a Custom Model from Scratch

### Full workflow

```
┌────────────────────────────────────────────────────────────────┐
│  NPU Model Development Pipeline                                │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  On Windows PC                                                 │
│  ┌───────────┐    ┌───────────┐    ┌───────────┐             │
│  │ 1. Train  │ →  │ 2. Export │ →  │ 3. Convert│             │
│  │   model   │    │   ONNX    │    │   NBG     │             │
│  │ PyTorch   │    │ torch.onnx│    │ ACUITY    │             │
│  └───────────┘    └───────────┘    └───────────┘             │
│         ↓                ↓                ↓                   │
│   .pth / .h5         .onnx           .nb → transfer to board │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  On A7Z board                                                  │
│  ┌───────────┐    ┌───────────┐    ┌───────────┐             │
│  │4. Pre-proc│ →  │5. Infer   │ →  │6. Post-proc│            │
│  │ img→.dat  │    │  vpm_run  │    │  parse out │            │
│  └───────────┘    └───────────┘    └───────────┘             │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

### Step 1: Train and export the model (PC)

#### PyTorch → ONNX

```python
import torch
import torch.onnx

model = YourModel()
model.load_state_dict(torch.load('model.pth'))
model.eval()

dummy_input = torch.randn(1, 3, 224, 224)

torch.onnx.export(
    model, dummy_input, 'model.onnx',
    input_names=['input'],
    output_names=['output'],
    dynamic_axes={'input': {0: 'batch_size'},
                  'output': {0: 'batch_size'}}
)
print("ONNX model exported")
```

#### TensorFlow/Keras → ONNX

```python
import tensorflow as tf
import tf2onnx

model = tf.keras.models.load_model('model.h5')
spec = (tf.TensorSpec((None, 224, 224, 3), tf.float32, name="input"),)
model_proto, _ = tf2onnx.convert.from_keras(
    model, input_signature=spec, output_path='model.onnx'
)
print("ONNX model exported")
```

---

### Step 2: Convert ONNX → NBG (PC + Docker)

#### Get the ACUITY Docker image

```powershell
# Download docker_images_v2.0.x.zip from http://dl.allwinnertech.com/pub/NPU/
cd C:\Downloads\docker_images_v2.0.x
tar -xf ubuntu-npu_v2.0.10.tar.zip
docker load -i ubuntu-npu_v2.0.10.tar
docker images   # should show ubuntu-npu v2.0.10
```

#### Create the container

```powershell
mkdir C:\acuity_work
docker run --ipc=host -itd -v C:\acuity_work:/workspace --name allwinner_acuity ubuntu-npu:v2.0.10 /bin/bash
docker exec -it allwinner_acuity /bin/bash
```

#### Convert the model (inside the container)

```bash
# Copy ONNX model into the workspace
cp /workspace/model.onnx /workspace/

cd /workspace/acuity_toolkit
python3 convert.py \
  --model model.onnx \
  --output model.nb \
  --input_shape "1,3,224,224" \
  --output_name "output" \
  --quantize \
  --platform a733
```

#### Transfer to the board

```powershell
# Method 1: SCP
scp C:\acuity_work\model.nb radxa@<board-ip>:/home/radxa/npu_test/

# Method 2: USB drive — copy, plug in, copy on board
```

---

### Step 3: Run inference on the board

```bash
cd ~/npu_test/ai-sdk/examples/vpm_run

# Pre-process image
python3 prepare_input.py your_image.jpg input.dat 224 224

# Create config
cat > sample_custom.txt << 'EOF'
[network]
./model.nb
[input]
./input.dat
EOF

# Run
export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
./vpm_run -s sample_custom.txt -l 1 -b 0 --show_top5 1
```

---

## Appendix

### A. Quick Reference

#### NPU version by SoC

| SoC | NPU version | Build flags |
|---|---|---|
| A733 | v2.0 | `AI_SDK_PLATFORM=a733 NPU_SW_VERSION=v2.0` |
| T527 | v1.13 | `AI_SDK_PLATFORM=t527 NPU_SW_VERSION=v1.13` |

#### Standard input sizes and .dat file sizes

| Model | Input | .dat size |
|---|---|---|
| LeNet | 28×28×1 | 784 bytes |
| ResNet50 | 224×224×3 | 602,112 bytes |
| YOLOv5 | 640×640×3 | 4,915,200 bytes |
| YOLACT | 550×550×3 | 3,630,000 bytes |

### B. File Format Reference

| Extension | Format | Purpose |
|---|---|---|
| `.pth` | PyTorch checkpoint | Training export |
| `.h5` | Keras model | Training export |
| `.onnx` | ONNX | Intermediate format |
| `.nb` / `.nbg` | NBG | NPU-executable model |
| `.dat` | Binary data | Input tensor |
| `.tensor` | Tensor file | Input data (ACUITY format) |

### C. Useful Links

- [ACUITY environment setup](https://docs.radxa.com/cubie/a7a/app-dev/npu-dev/cubie-acuity-env)
- [vpm_run usage guide](https://docs.radxa.com/cubie/a7a/app-dev/npu-dev/cubie-vpm-run)
- [YOLOv5 example](https://docs.radxa.com/cubie/a7a/app-dev/npu-dev/cubie_yolov5)
- [ResNet50 example](https://docs.radxa.com/cubie/a7a/app-dev/npu-dev/cubie_resnet50)
- Allwinner NPU SDK: http://dl.allwinnertech.com/pub/NPU/
- ai-sdk source: https://github.com/ZIFENG278/ai-sdk

---

## Final Checklist

### On the board

- [ ] `/dev/vipcore` present
- [ ] `vipcore` module loaded
- [ ] `vpm_run` binary compiled
- [ ] `LD_LIBRARY_PATH` set
- [ ] Pillow installed (`pip3 install Pillow --user`)

### Model ready

- [ ] `.nb` model file present
- [ ] Pre-processed `.dat` input file present
- [ ] `.txt` config file created

### Run inference

- [ ] Library path exported
- [ ] Config file format correct
- [ ] `vpm_run` executes without errors
- [ ] Output inspected

---

**Key reminder:**
- **A7Z = Allwinner A733 = VIPLite = `.nb` model** ✅
- **Rock 5B = RK3588 = RKNN = `.rknn` model** ❌
- **Do not mix them up.**

---
*Document version: v2.0 | Last updated: 2025-01-18 | Authors: Claude & user collaboration*
