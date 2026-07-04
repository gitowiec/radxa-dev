# Radxa Cubie A7Z NPU User Guide

> 📖 **Beginner-friendly guide to NPU development**

---

## What is an NPU?

| Component | Analogy |
|---|---|
| **CPU** | A university professor — can solve any problem but relatively slowly |
| **GPU** | An army of primary-school students — massive parallelism for simple repeated operations |
| **NPU** | A mathematics prodigy — purpose-built for matrix multiplication and neural network inference, blindingly fast |

**A7Z NPU specs:**
- Compute: 3 TOPS (3 trillion operations per second)
- Dedicated AI inference accelerator
- Use cases: face recognition, object detection, speech recognition, etc.

---

## Overview: the complete workflow

```
┌─────────────────────────────────────────────────────────────┐
│  Complete NPU development pipeline                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Model conversion — on Windows PC                            │
│  ┌──────────┐      ┌──────────┐      ┌──────────┐          │
│  │ Trained  │  →   │ ACUITY   │  →   │ NBG model│          │
│  │  model   │      │ toolkit  │      │ (NPU-    │          │
│  │ .onnx    │      │ Docker   │      │ readable)│          │
│  │ .tflite  │      │ container│      │          │          │
│  └──────────┘      └──────────┘      └──────────┘          │
│         ↓                                      ↓            │
│  Python/PyTorch                      Binary recipe (.nb)    │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Inference — on the A7Z board                               │
│  ┌──────────┐      ┌──────────┐      ┌──────────┐          │
│  │ NBG model│  →   │ vpm_run  │  →   │  Result  │          │
│  │ + input  │      │  runner  │      │ (scores) │          │
│  │  data    │      │          │      │          │          │
│  └──────────┘      └──────────┘      └──────────┘          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Part 1: Running NPU Inference on the A7Z Board

### Prerequisites

```bash
# 1. Check the NPU device exists
ls -l /dev/vipcore
# Expected: crw-rw-rw- 1 root root 199, 0 ... /dev/vipcore

# 2. Check the NPU driver is loaded
lsmod | grep vipcore
# Expected: vipcore 249856 0

# 3. Check NPU frequency
cat /sys/class/devfreq/3600000.npu/cur_freq
# Expected: ~1008000000 (1008 MHz, full speed)
```

### Step 1: Get the ai-sdk source

```bash
cd ~
mkdir -p npu_test
cd npu_test
# Clone or upload the ai-sdk directory
```

**Directory layout:**
```
~/npu_test/ai-sdk/
├── examples/
│   ├── vpm_run/          # ← the tool we build
│   ├── resnet50/         # ResNet50 image classification example
│   ├── lenet/            # LeNet handwritten digit recognition example
│   └── ...
├── viplite-tina/         # NPU runtime libraries
├── models/               # Model files
└── machinfo/             # Platform config
```

### Step 2: Build vpm_run

```bash
cd ~/npu_test/ai-sdk/examples/vpm_run
make clean
# Critical: specify the A733 platform and v2.0 SDK version
make AI_SDK_PLATFORM=a733 NPU_SW_VERSION=v2.0
ls -lh vpm_run   # should see an ~80 KB executable
```

**Common build errors:**

| Error | Cause | Fix |
|---|---|---|
| `gcc: command not found` | Build tools not installed | `sudo apt install build-essential` |
| `g++: command not found` | C++ compiler missing | `sudo apt install g++` |
| `-lNBGlinker` not found | Wrong platform flag | Must use `AI_SDK_PLATFORM=a733` |

### Step 3: Prepare test files

```bash
cd ~/npu_test/ai-sdk/examples/vpm_run

# Copy model and input data
cp ../../examples/lenet/model/v3/lenet.nb .
cp ../../examples/lenet/input_data/lenet.dat .

ls -lh lenet.*
# lenet.nb  - model (~434 KB)
# lenet.dat - input (784 bytes)
```

### Step 4: Create the config file

`vpm_run` reads a config file that specifies the model and input:

```bash
cat > sample_lenet.txt << 'EOF'
[network]
./lenet.nb
[input]
./lenet.dat
EOF
```

**Format explanation:**
```
[network]     ← which model to use
./lenet.nb

[input]       ← input data
./lenet.dat
```

### Step 5: Run inference

```bash
# Set library path
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/

# Run
./vpm_run -s sample_lenet.txt -l 1 --show_top5 1 -b 0
```

**Parameter reference:**

| Flag | Meaning |
|---|---|
| `-s sample_lenet.txt` | Config file to use |
| `-l 1` | Run inference 1 time |
| `--show_top5 1` | Print top-5 results |
| `-b 0` | Full output, no post-processing skip |

**Expected output:**
```
init vip lite, driver version=0x00020003...
VIPLite driver software version 2.0.3.2-AW-2024-08-30
vip lite init OK.

create network 0: 1245 us.
input 0 dim 28 28 1 1, data_format=2

run time for this network 0: 415 us.
profile inference time=126us, cycle=64152

******* nb TOP5 ********
 --- Top5 ---
  0: 1.000000    ← digit "0" recognised with 100% confidence
  1: 0.000000
  2: 0.000000
  ...
```

---

## Common Pitfalls

### Pitfall 1: Model file not found

**Symptom:**
```
Checking file ./lenet.nb failed.
Network binary file ./lenet.nb can't be found.
```

**Fix:**
```bash
ls -la lenet.nb
cp ../../examples/lenet/model/v3/lenet.nb .
```

### Pitfall 2: Shared library not found

**Symptom:**
```
error while loading shared libraries: libNBGlinker.so: cannot open shared object file
```

**Fix:**
```bash
# Temporary (lost on terminal restart)
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/

# Permanent (add to ~/.bashrc)
echo 'export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/' >> ~/.bashrc
source ~/.bashrc
```

### Pitfall 3: Version mismatch (A733 vs T527)

**Symptom:**
```
create network failed.
NPU version mismatch
```

**Platform reference:**

| Board | SoC | NPU version | Build command |
|---|---|---|---|
| Cubie A7Z | A733 | v2.0 | `make AI_SDK_PLATFORM=a733 NPU_SW_VERSION=v2.0` |
| Other T527 boards | T527 | v1.13 | `make AI_SDK_PLATFORM=t527 NPU_SW_VERSION=v1.13` |

### Pitfall 4: RKNN vs VIPLite confusion (the most common newcomer mistake)

**❌ Wrong assumption:** "It's a Radxa board so I need RKNN"
**✅ Correct understanding:**

| Item | Rockchip (RK3588) | Allwinner (A733) |
|---|---|---|
| SoC vendor | Rockchip | Allwinner |
| Representative board | Rock 5B | Cubie A7Z |
| NPU vendor | Rockchip (proprietary) | VeriSilicon (Vivante) |
| Model format | `.rknn` | `.nb` / `.nbg` |
| Runtime tool | `rknn_server` | `vpm_run` |
| SDK | RKNN-Toolkit2 | VIPLite / ACUITY |

**Do NOT install RKNN on A7Z.** It uses a completely different NPU and will not work.

---

## Part 2: Model Conversion on PC (ACUITY Toolkit)

### Workflow overview

```
Your model              Conversion tool            NPU-executable model
┌──────────┐          ┌──────────┐              ┌──────────┐
│ PyTorch  │          │  ACUITY  │              │   .nb    │
│  model   │  →       │ Docker   │  →           │  NBG fmt │
│ .pth     │          │ container│              │          │
└──────────┘          └──────────┘              └──────────┘
```

### Step 1: Install Docker (Windows)

1. Download Docker Desktop from https://www.docker.com/products/docker-desktop/
2. Install and launch; wait for "Docker Desktop is running"

### Step 2: Get the ACUITY Docker image

1. Go to the Allwinner download portal: http://dl.allwinnertech.com/pub/NPU/
2. Download `docker_images_v2.0.x.zip` (~4 GB)
3. Load the image:

```powershell
cd C:\Users\YourUser\Downloads\docker_images_v2.0.x
tar -xf ubuntu-npu_v2.0.10.tar.zip
docker load -i ubuntu-npu_v2.0.10.tar
docker images   # should show: ubuntu-npu  v2.0.10
```

### Step 3: Create the Docker container

```powershell
mkdir C:\acuity_work
docker run --ipc=host -itd -v C:\acuity_work:/workspace --name allwinner_v2.0.10 ubuntu-npu:v2.0.10 /bin/bash
docker ps -a
```

### Step 4: Convert a model (PyTorch → NBG example)

```bash
# Inside the container
cd /workspace/models

# 1. Export to ONNX
python3 << 'EOF'
import torch
model = YourModelClass()
model.load_state_dict(torch.load('model.pth'))
model.eval()
dummy_input = torch.randn(1, 3, 224, 224)
torch.onnx.export(model, dummy_input, 'model.onnx',
                  input_names=['input'], output_names=['output'])
print("ONNX model exported")
EOF

# 2. Convert to NBG using ACUITY
cd /workspace/acuity_toolkit
python3 convert.py \
  --model ../models/model.onnx \
  --output ../converted/model.nb \
  --input_shape "1,3,224,224" \
  --output_name "output" \
  --quantize \
  --platform a733
```

### Step 5: Transfer the model to the board

```powershell
# Copy out of the container
docker cp allwinner_v2.0.10:/workspace/converted/model.nb C:\acuity_work\model.nb

# SCP to the board
scp C:\acuity_work\model.nb radxa@<board-ip>:/home/radxa/npu_test/
```

---

## Practical Tips

### Quick alias

```bash
# Add to ~/.bashrc
alias vpm='export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/ && ~/npu_test/ai-sdk/examples/vpm_run/vpm_run'

source ~/.bashrc
# Then just:
vpm -s sample.txt -l 1 --show_top5 1 -b 0
```

### Batch test script

```bash
cat > test_all_models.sh << 'EOF'
#!/bin/bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
VPM_RUN=~/npu_test/ai-sdk/examples/vpm_run/vpm_run

echo "Testing all models..."
echo "===================="

echo "1. LeNet digit recognition"
$VPM_RUN -s sample_lenet.txt -l 10 -b 1
echo ""
EOF

chmod +x test_all_models.sh
./test_all_models.sh
```

---

## File Format Reference

| Extension | Format | Purpose | Produced by |
|---|---|---|---|
| `.pth` | PyTorch checkpoint | Trained model | PyTorch |
| `.onnx` | ONNX | Intermediate format | `torch.onnx.export()` |
| `.tflite` | TensorFlow Lite | Google's mobile format | TensorFlow |
| `.nb` / `.nbg` | NBG | NPU executable | ACUITY toolkit |
| `.dat` | Binary data | Input tensor | ACUITY inference |
| `.tensor` | Tensor file | Input data | ACUITY IDE |

---

## References

- [ACUITY Toolkit environment setup](https://docs.radxa.com/cubie/a7a/app-dev/npu-dev/cubie-acuity-env)
- [vpm_run usage](https://docs.radxa.com/cubie/a7a/app-dev/npu-dev/cubie-vpm-run)
- [NPU development guide](https://docs.radxa.com/cubie/a7z/app-dev/npu-dev)
- Allwinner NPU SDK: http://dl.allwinnertech.com/pub/NPU/
- ai-sdk source: https://github.com/ZIFENG278/ai-sdk

---

## Pre-inference Checklist

- [ ] `/dev/vipcore` exists?
- [ ] `vipcore` kernel module loaded?
- [ ] `vpm_run` compiled?
- [ ] `LD_LIBRARY_PATH` set?
- [ ] `.nb` model file ready?
- [ ] Input data (`.dat` or `.tensor`) ready?
- [ ] Config file (`.txt`) created?

All checked → run inference!

---

**Key reminder:**
- **A7Z = Allwinner A733 = VeriSilicon NPU = VIPLite = `.nb` model format**
- **Rock 5B = RK3588 = Rockchip NPU = RKNN = `.rknn` model format**
- **Do not mix them up.**

---
*Authors: Claude & user collaboration | Date: 2025-01-18 | Version: v1.0*
