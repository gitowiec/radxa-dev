# Radxa Cubie A7Z — Hardware Reference Sheet

> 📘 **Complete hardware specifications and development reference**

---

## Table of Contents

1. [Hardware Specs](#hardware-specs)
2. [System Info](#system-info)
3. [CPU Architecture](#cpu-architecture)
4. [NPU Configuration](#npu-configuration)
5. [GPU Configuration](#gpu-configuration)
6. [Memory and Storage](#memory-and-storage)
7. [Interfaces](#interfaces)
8. [Network and Wireless](#network-and-wireless)
9. [Thermal Management](#thermal-management)
10. [Kernel and Drivers](#kernel-and-drivers)
11. [Development Environment](#development-environment)
12. [GPIO Pinout](#gpio-pinout)
13. [Performance Benchmarks](#performance-benchmarks)

---

## Hardware Specs

### Board Identity

```
Product: Radxa Cubie A7Z
Device Tree Compatible: radxa,cubie-a7z / arm,sun60iw2p1 / sun60iw2
SoC: Allwinner A733
```

### Key Parameters

| Item | Value | Notes |
|---|---|---|
| **SoC** | Allwinner A733 | ARM64, 8 cores |
| **CPU** | 2× Cortex-A76 @ 2.0 GHz + 6× Cortex-A55 @ 1.8 GHz | big.LITTLE |
| **NPU** | VeriSilicon VIPCore | 3 TOPS |
| **GPU** | Imagination BXM-4-64 MC1 | OpenGL ES 3.2 |
| **RAM** | LPDDR4/4X 8 GB | |
| **Storage** | eMMC 29 GB | expandable via TF card |
| **Form factor** | 65 mm × 30 mm | Pi Zero footprint |

### Official Resources

- [Product Brief PDF](https://dl.radxa.com/cubie/a7z/docs/radxa_cubie_a7z_product_brief_zh.pdf)
- [Official Documentation](https://docs.radxa.com/cubie/a7z)

---

## System Info

### Operating System

```
PRETTY_NAME="Debian GNU/Linux 11 (bullseye)"
VERSION_ID="11"
VERSION_CODENAME=bullseye
Architecture: aarch64
```

### Kernel

```
Linux radxa-cubie-a7z 5.15.147-7-a733 #7 SMP PREEMPT Wed Aug 20 13:06:29 UTC 2025 aarch64
Kernel: 5.15.147-7-a733 (Radxa custom kernel)
```

### Boot Parameters

```
root=UUID=dda3891f-a196-4377-be03-6fda49c5c988
console=ttyAS0,115200n8
rootwait clk_ignore_unused
mac_addr=08:51:49:dc:49:bf
mac1_addr=08:51:49:dc:49:be
cgroup_enable=cpuset
cgroup_enable=memory
swapaccount=1
```

---

## CPU Architecture

### Core Layout

```
CPU implementer: 0x41 (ARM)
CPU variant: 0x2
CPU part: 0xd05 (Cortex-A55)
CPU revision: 0

Core layout:
- CPU 0-1: Cortex-A76 (performance cores) @ 416-2002 MHz
- CPU 2-7: Cortex-A55 (efficiency cores)  @ 416-1800 MHz

Total: 8 cores / 8 threads
BogoMIPS: 48.00
```

### CPU Frequency Scaling

```bash
# Read current frequency
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq

# Frequency range
min_freq: 416000 kHz
max_freq: 2002000 kHz

# Available governors
governor: schedutil / performance / powersave
```

### Performance vs Efficiency Cores

| Core type | Count | Frequency range | Use case |
|---|---|---|---|
| **Cortex-A76** | 2 | 416 MHz – 2.0 GHz | High-performance tasks |
| **Cortex-A55** | 6 | 416 MHz – 1.8 GHz | Low-power / background tasks |

---

## NPU Configuration

### Basic Info

```
Device node: /dev/vipcore
Permissions: crw-rw-rw- (all users can read/write)
Device ID: 199, 0

Driver module: vipcore (249 KB)
Driver version: 0x00020003
Software version: VIPLite 2.0.3.2-AW-2024-08-30
```

### Specifications

| Item | Value | Notes |
|---|---|---|
| **NPU model** | VeriSilicon VIPCore | integrated in Allwinner A733 |
| **Compute** | 3 TOPS | 3 trillion ops/s |
| **Memory-mapped address** | 0x3600000 | |
| **Device count** | 1 | single NPU |
| **Core count** | 1 | single core |

### Frequency Control

```
sysfs path: /sys/class/devfreq/3600000.npu/

Governor: performance
Current frequency: 1008000000 Hz (1008 MHz)
Minimum frequency:  492000000 Hz  (492 MHz)
Maximum frequency: 1008000000 Hz (1008 MHz)

Available governors:
- performance        (always max frequency)
- simple_ondemand    (scale on demand)
- userspace          (manual control)
- sunxi_actmon       (Allwinner activity monitor)
```

### Software Stack

```
SDK: VIPLite / ACUITY Toolkit
NPU_SW_VERSION: v2.0 (A733-specific)

Library path:
~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/

Key libraries:
- libNBGlinker.so  (NBG model linker)
- libVIPhal.so     (VIP hardware abstraction layer)
```

### Thermal

```
Thermal zone: /sys/class/thermal/thermal_zone5 (npu_thermal_zone)

Current temperature: ~38°C
Trip points:
- 60°C: fan activation
- 110°C: critical shutdown
```

### Model Formats

| Format | Extension | Purpose |
|---|---|---|
| NBG | `.nb` / `.nbg` | NPU-executable model |
| ONNX | `.onnx` | Intermediate format (needs conversion) |
| PyTorch | `.pth` | Training checkpoint (needs conversion) |

---

## GPU Configuration

### Basic Info

```
Device nodes:
/dev/dri/card0        (primary display)
/dev/dri/card1        (GPU device)
/dev/dri/renderD128   (render device)

Driver: panfrost / lima (Mesa)
GPU: platform-1800000.gpu (Allwinner GPU)
```

### Specifications

| Item | Value | Notes |
|---|---|---|
| **GPU model** | Imagination BXM-4-64 MC1 | PowerVR family |
| **Memory-mapped address** | 0x18000000 | |
| **API support** | OpenGL ES 3.2 | mobile graphics |
| **Vulkan** | TBD | possibly supported |

### Frequency Control

```
sysfs path: /sys/class/devfreq/1800000.gpu/
Governor: TBD
Current frequency: TBD
```

---

## Memory and Storage

### RAM

```
Total:     8118572 kB  (~8 GB)
Available: 5821484 kB  (~5.6 GB)
Cached:    4836864 kB  (~4.6 GB)
Swap:      3999996 kB  (~4 GB, zram compressed)
```

### Memory Breakdown

| Region | Size | Description |
|---|---|---|
| **MemTotal** | 7.7 GB | Total physical RAM |
| **MemAvailable** | 5.6 GB | Available for applications |
| **Buffers** | 146 MB | File buffer cache |
| **Cached** | 4.6 GB | Page cache |
| **Swap** | 3.9 GB | zram compressed swap |

### Storage

```
Device: /dev/mmcblk0 (eMMC)
Total capacity: 29.1 GB
Partitions:
├─ mmcblk0p1:   16 MB   /config    (configuration)
├─ mmcblk0p2:  300 MB   /boot/efi  (EFI)
└─ mmcblk0p3: 28.8 GB   /          (root filesystem)

Used: 12 GB (43%)
Free: 16 GB
```

### Filesystem

| Mount | Device | Size | Used | Free |
|---|---|---|---|---|
| `/` | mmcblk0p3 | 29G | 12G | 16G |
| `/boot/efi` | mmcblk0p2 | 300M | 8K | 300M |
| `/config` | mmcblk0p1 | 16M | 6K | 16M |

---

## Interfaces

### I2C

```
Controllers: 3
/dev/i2c-13  (TWI 3: PMIC, 0x36 — AXP2101)
/dev/i2c-14  (TWI 4: HDMI, 0x4e)
/dev/i2c-20  (HDMI CEC)

Known devices:
- 13-0036: AXP2101 PMIC (power management)
- 14-004e: HDMI EDID
```

### UART

```
Controllers: multiple
Main ports:
- ttyAS0: 115200n8 (debug serial)
- /dev/ttyS0: UART 0
- /dev/ttyS1: UART 1

sysfs paths:
/sys/devices/platform/soc@3000000/2500000.uart/
/sys/devices/platform/soc@3000000/2501000.uart/
```

### GPIO

```
Controller: sunxi-pinctrl
Count: TBD

Export via /sys/class/gpio/
```

### SPI

```
SPI buses: TBD
/sys/bus/spi/devices/
```

---

## Network and Wireless

### WiFi

```
Interface: wlan0
MAC: f4:ab:5c:e1:e8:bc
Driver: aic8800_fdrv (AIC8800D80)
Chip: AICSemi AIC 8800D80
Mode: 2.4 GHz / 5 GHz (WiFi 6)

Kernel module: aic8800_fdrv (479 KB)
Firmware: aic8800-firmware
```

### Bluetooth

```
Driver: bluetooth + aic_btusb
Protocol: BLE + Classic

hci0: TBD
```

### Ethernet

```
On-board Ethernet: TBD (may require USB adapter)
```

---

## Thermal Management

### Thermal Zones

```
Total zones: 7+

1. cpul_thermal_zone  (CPU big cores)    — ~39°C
2. cpub_thermal_zone  (CPU little cores) — ~37.7°C
3. cpul_idle_zone     (big cores idle)   — ~37.7°C
4. cpub_idle_zone     (little cores idle)— ~39°C
5. gpu_thermal_zone   (GPU)              — ~38.1°C
6. npu_thermal_zone   (NPU)              — ~38.3°C
7. ddr_thermal_zone   (DDR)              — ~38.3°C
8. skin_zone          (board surface)    — ~31.8°C
```

### Trip Points

| Zone | Active | Passive | Critical |
|---|---|---|---|
| CPU big cores | 60°C | 90°C | 110°C |
| CPU little cores | 60°C | 90°C | 110°C |
| GPU | 90°C | 100°C | 110°C |
| NPU | 60°C | 110°C | — |
| DDR | 90°C | 100°C | 110°C |
| Board surface | 50°C | — | — |

### Fan Control

```
Driver: pwm_fan (16 KB)
PWM device: /sys/class/hwmon/hwmonX/pwm1

Control mode: automatic (step_wise governor)
Activation temperature: 60°C
Speed levels: 0–4 (5 steps)
```

```bash
# Fan status
cat /sys/class/hwmon/hwmon*/name | grep pwmfan

# PWM value
cat /sys/class/hwmon/hwmonX/pwm1

# Thermal policy
cat /sys/class/thermal/thermal_zone0/policy
# output: step_wise
```

---

## Kernel and Drivers

### Loaded Kernel Modules

```
binfmt_misc     — binary format handler
rfcomm          — Bluetooth RFCOMM
cmac            — MAC authentication
algif_hash      — hash algorithm interface
aes_generic     — AES encryption
ecb             — ECB cipher mode
algif_skcipher  — symmetric key cipher interface
af_alg          — crypto algorithm framework
bnep            — Bluetooth Network Encapsulation
aic8800_fdrv    — AIC8800 WiFi (479 KB)
aic_btusb       — AIC Bluetooth USB
sha256_generic  — SHA256
bluetooth       — Bluetooth core (430 KB)
cfg80211        — wireless config framework (389 KB)
libaes          — AES library
vfat            — VFAT filesystem
fat             — FAT filesystem
zstd            — ZSTD compression
zram            — compressed RAM swap
zsmalloc        — zsmalloc allocator
snd_soc_sunxi_* — audio drivers
pwm_fan         — PWM fan controller (16 KB)
```

### Installed Firmware Packages

```
aic8800-firmware           — AIC8800 WiFi/Bluetooth
firmware-amd-graphics      — AMD GPU
firmware-brcm80211         — Broadcom WiFi
firmware-iwlwifi           — Intel WiFi
firmware-linux             — generic Linux firmware
firmware-realtek           — Realtek NIC
```

### Platform Devices

```
allwinner,sunxi-phy-switcher    — PHY switcher
allwinner,sun60iw2_clock_ddr    — DDR clock
allwinner,iommu-v20             — IOMMU
allwinner,sun8i-nmi             — NMI controller
allwinner,sun60iw2-pck          — PCK
allwinner,dsufreq               — DSU frequency
allwinner,sun60iw2-dmc          — DMC
allwinner,npu-operating-points  — NPU OPP table
arm,psci-1.0                    — PSCI power interface
gpio-leds                       — GPIO LEDs
```

---

## Development Environment

### Build Tools

```
GCC: 10.2.1 (Debian 10.2.1-6)
Make: GNU Make 4.3
Python: 3.9 (default)

Compilers available:
- gcc  (C)
- g++  (C++, install separately if needed)
```

### Python Environment

```
Python 3.9.2
pip: installed

Pre-installed packages:
- Pillow (image processing)

Recommended additional packages:
- numpy        (numerical computing)
- opencv-python (computer vision — install from apt, not pip)
```

### NPU SDK Layout

```
Path: ~/npu_test/ai-sdk/

Tools:
- vpm_run           (NPU inference runner)
- prepare_input.py  (image pre-processing helper)

SDK components:
- viplite-tina/     (NPU runtime libraries)
- examples/
  - lenet/          (handwritten digit recognition)
  - resnet50/       (image classification)
  - yolov5/         (object detection)
  - yolact/         (instance segmentation)
  - vpm_run/        (inference tool source)
  - multi_thread/   (multi-threaded inference)
```

---

## GPIO Pinout

```
See official pin documentation:
https://docs.radxa.com/cubie/a7z/hardware/gpio

Main signals on the 40-pin header:
- GPIO: multiple programmable IO
- UART: 2 serial ports
- I2C: 2 I2C buses
- SPI: 1-2 SPI buses
- PWM: PWM output
- Power: 5V, 3.3V, GND
```

---

## Performance Benchmarks

### NPU Inference Times

| Model | Parameters | Inference time | Application |
|---|---|---|---|
| LeNet | ~20 KB | 0.126 ms | Handwritten digit recognition |
| ResNet50 | ~100 MB | 7.5 ms | Image classification |
| YOLOv5s | ~15 MB | 26 ms | Object detection |
| YOLACT | ~100 MB | 100 ms | Instance segmentation |

### CPU Performance

```
Integer performance: TBD
FP performance: TBD
Memory bandwidth: TBD
```

### GPU Performance

```
OpenGL ES: TBD
Render performance: TBD
```

---

## Debug Information

### Device Tree

```bash
# Board model
cat /proc/device-tree/model

# Compatibility string
cat /proc/device-tree/compatible

# NPU status
cat /proc/device-tree/soc@3000000/npu@3600000/status
# output: "okay"

# GPU status
cat /proc/device-tree/soc@3000000/gpu@18000000/status
# output: "okay"
```

### System Log

```bash
sudo dmesg | grep -E "NPU|GPU|Mali|Vivante|vip"
```

### Quick Health Commands

```bash
ls -l /dev/vipcore
lsmod | grep vipcore
cat /sys/class/devfreq/3600000.npu/cur_freq
cat /sys/class/thermal/thermal_zone*/temp | awk '{print $1/1000"°C"}'
```

---

## References

### Official Documentation

- [Radxa Cubie A7Z Home](https://docs.radxa.com/cubie/a7z)
- [Hardware Brief](https://dl.radxa.com/cubie/a7z/docs/radxa_cubie_a7z_product_brief_zh.pdf)
- [GPIO Pinout](https://docs.radxa.com/cubie/a7z/hardware/gpio)
- [Heatsink Design](https://docs.radxa.com/cubie/a7z/hardware/heat-sink)
- [NPU Development](https://docs.radxa.com/cubie/a7z/app-dev/npu-dev)
- [Ollama on A7Z](https://docs.radxa.com/cubie/a7z/app-dev/ollama-dev)

### SDKs and Tools

- [ai-sdk source](https://github.com/ZIFENG278/ai-sdk)
- [ACUITY Toolkit](http://dl.allwinnertech.com/pub/NPU/)
- [VIPLite documentation](https://docs.radxa.com/cubie/a7a/app-dev/npu-dev/cubie-acuity-env)

### Community

- [Radxa Forum](https://forum.radxa.com/)
- [Radxa GitHub](https://github.com/radxa)

---

## Quick Checklist

### Hardware

- [ ] `/dev/vipcore` present
- [ ] `/dev/dri/renderD128` present
- [ ] WiFi available (wlan0)
- [ ] Bluetooth available
- [ ] Fan operating correctly

### Software

- [ ] NPU driver loaded (vipcore)
- [ ] GPU driver loaded
- [ ] Kernel: 5.15.147-7-a733
- [ ] OS: Debian 11 bullseye
- [ ] Python 3 available

### Development Environment

- [ ] gcc/g++ compiler
- [ ] make build tool
- [ ] vpm_run binary compiled
- [ ] LD_LIBRARY_PATH set
- [ ] NPU SDK path correct

---

## Changelog

- **v1.0** (2025-01-18): Initial version — full hardware info extracted

---
*Document generated: 2025-01-18 | Hardware: Radxa Cubie A7Z | Kernel: 5.15.147-7-a733*
*Authors: Claude & user collaboration*
