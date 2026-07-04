# Radxa Cubie A7Z Board Health Check — Command Reference

> 🩺 **Quick-reference for monitoring board health**

---

## Table of Contents

1. [One-command health check](#one-command-health-check)
2. [Commands by category](#commands-by-category)
3. [Healthy baseline values](#healthy-baseline-values)
4. [Problem diagnosis](#problem-diagnosis)
5. [Development-scenario guidance](#development-scenario-guidance)

---

## One-Command Health Check

### Method 1: Use the health-check script (recommended)

```bash
chmod +x ~/npu_test/board_checkup.sh

~/npu_test/board_checkup.sh quick    # quick check
~/npu_test/board_checkup.sh detail   # detailed hardware info
~/npu_test/board_checkup.sh perf     # performance benchmark
~/npu_test/board_checkup.sh dev      # dev environment check
~/npu_test/board_checkup.sh diag     # diagnostics mode
~/npu_test/board_checkup.sh report   # generate health report
~/npu_test/board_checkup.sh          # interactive menu
~/npu_test/board_checkup.sh all      # run all checks
```

### Method 2: Single-line snapshot

```bash
echo "=== CPU ===" && lscpu | grep "CPU(s)" && \
echo "=== Memory ===" && free -h && \
echo "=== Storage ===" && df -h / && \
echo "=== NPU ===" && ls -l /dev/vipcore && \
echo "=== Temperature ===" && cat /sys/class/thermal/thermal_zone*/temp | awk '{print $1/1000"°C"}' && \
echo "=== Load ===" && uptime
```

---

## Commands by Category

### 1. CPU

```bash
# Model and core count
lscpu | grep -E "Architecture|CPU\(s\)|Model name"

# Current / min / max frequency
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_min_freq
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_max_freq

# Usage
top -bn1 | grep "Cpu(s)"

# Governor
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor

# Single-core benchmark
time for i in {1..10000}; do echo "scale=20; 4*a(1)" | bc -l > /dev/null; done

# Stress test (8 cores)
stress --cpu 8 --timeout 10s
```

### 2. Memory

```bash
# Usage overview
free -h

# Detailed
cat /proc/meminfo | head -20

# Swap
free | awk 'NR==3{print "Swap:", $3, "/", $2}'

# Write speed
dd if=/dev/zero of=/tmp/memtest bs=1M count=100 conv=fdatasync
rm /tmp/memtest
```

### 3. Storage

```bash
# Disk usage
df -h

# Partition layout
lsblk

# eMMC info
sudo fdisk -l /dev/mmcblk0

# Sequential read speed
sudo hdparm -t /dev/mmcblk0
```

### 4. NPU

```bash
# Device node
ls -l /dev/vipcore

# Driver
lsmod | grep vipcore

# Frequency
cat /sys/class/devfreq/3600000.npu/cur_freq
cat /sys/class/devfreq/3600000.npu/min_freq
cat /sys/class/devfreq/3600000.npu/max_freq

# Temperature
cat /sys/class/thermal/thermal_zone5/temp | awk '{print $1/1000"°C"}'

# Governor
cat /sys/class/devfreq/3600000.npu/governor
cat /sys/class/devfreq/3600000.npu/available_governors

# Performance test
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
cd ~/npu_test/ai-sdk/examples/vpm_run
./vpm_run -s sample_resnet50.txt -l 100 -b 1
./vpm_run -s sample_lenet.txt -l 100 -b 1
```

### 5. GPU

```bash
# Device nodes
ls -l /dev/dri/*

# Frequency
cat /sys/class/devfreq/1800000.gpu/cur_freq 2>/dev/null

# Temperature
cat /sys/class/thermal/thermal_zone4/temp | awk '{print $1/1000"°C"}'

# Info (if glxinfo available)
glxinfo | grep -E "OpenGL vendor|OpenGL renderer|OpenGL version"
```

### 6. Network

```bash
# WiFi status
ip link show wlan0
iw dev wlan0 link
sudo iw dev wlan0 scan | less
iwconfig wlan0 2>/dev/null | grep "Link Quality"

# Bluetooth
rfkill list bluetooth
bluetoothctl list
bluetoothctl show

# Ethernet
ip link show eth0 2>/dev/null || ip link show enp*
ip addr show
ping -c 4 8.8.8.8
```

### 7. Temperature

```bash
# All thermal zones
for zone in /sys/class/thermal/thermal_zone*; do
    type=$(cat $zone/type)
    temp=$(cat $zone/temp | awk '{print $1/1000"°C"}')
    printf "%-20s: %s\n" "$type" "$temp"
done

# Trip point temperatures
cat /sys/class/thermal/thermal_zone*/trip_point_*_temp | head -20

# Fan status
cat /sys/class/hwmon/hwmon*/pwm1
cat /sys/class/hwmon/hwmon*/name | grep pwmfan
```

### 8. Power

```bash
# Battery (if present)
cat /sys/class/power_supply/battery/capacity 2>/dev/null

# PMIC
sudo i2cdump -y 1 0x36 0x00 0x10  # AXP2101

# Power supply state
cat /sys/class/power_supply/*/status
```

### 9. Kernel and Drivers

```bash
# Kernel version
uname -r

# All loaded modules
lsmod

# NPU-related modules
lsmod | grep -E "vip|npu|vivante"

# WiFi driver
lsmod | grep aic8800

# Driver version
modinfo vipcore

# Device tree
cat /proc/device-tree/model
cat /proc/device-tree/compatible
```

### 10. Interfaces

```bash
# GPIO
ls -la /sys/class/gpio/

# I2C
ls -la /dev/i2c-*
i2cdetect -y 1

# UART
ls -la /dev/tty*

# SPI
ls -la /dev/spidev*

# USB
lsusb
```

---

## Healthy Baseline Values

| Check | Healthy | Warning | Critical |
|---|---|---|---|
| **CPU temperature** | < 60°C | 60–80°C | > 80°C |
| **NPU temperature** | < 60°C | 60–80°C | > 80°C |
| **GPU temperature** | < 70°C | 70–90°C | > 90°C |
| **System load (1 min)** | < 2.0 | 2.0–4.0 | > 4.0 |
| **Memory usage** | < 80% | 80–90% | > 90% |
| **Storage usage** | < 80% | 80–90% | > 90% |
| **Swap usage** | < 10% | 10–30% | > 30% |
| **NPU frequency** | 1008 MHz | — | < 492 MHz |

### Quick composite health score

```bash
echo "Health score:" && \
score=0 && \
[ $(cat /sys/class/thermal/thermal_zone0/temp | awk '{print $1/1000}') -lt 60 ] && ((score+=20)) && \
[ $(free | awk 'NR==2{printf "%.0f", ($3/$2)*100}') -lt 80 ] && ((score+=20)) && \
[ $(df / | awk 'NR==2{print $5}' | sed 's/%//') -lt 80 ] && ((score+=20)) && \
[ -e /dev/vipcore ] && ((score+=20)) && \
[ $(echo "$(uptime | awk -F'load average:' '{print $2}' | awk '{print $1}') < 2" | bc) -eq 1 ] && ((score+=20)) && \
echo "$score/100" && \
[ $score -ge 80 ] && echo "Status: Excellent" || [ $score -ge 60 ] && echo "Status: Good" || echo "Status: Needs attention"
```

---

## Problem Diagnosis

### Problem 1: High CPU temperature (> 70°C)

```bash
cat /sys/class/thermal/thermal_zone0/temp | awk '{print $1/1000"°C"}'
cat /sys/class/hwmon/hwmon*/pwm1
top -bn1 | grep "Cpu(s)"
```

**Fix:**
```bash
echo powersave | sudo tee /sys/devices/system/cpu/cpufreq/policy0/scaling_governor
```

### Problem 2: NPU not working

```bash
ls -l /dev/vipcore
lsmod | grep vipcore
echo $LD_LIBRARY_PATH | grep viplite
cat /sys/class/devfreq/3600000.npu/cur_freq
```

**Fix:**
```bash
sudo modprobe vipcore
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
echo 'export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/' >> ~/.bashrc
```

### Problem 3: Low memory (> 90% usage)

```bash
free -h
ps aux --sort=-%mem | head -10
free | awk 'NR==3'
```

**Fix:**
```bash
sudo sync && sudo sysctl -w vm.drop_caches=3
```

### Problem 4: WiFi connectivity issues

```bash
ip link show wlan0
lsmod | grep aic8800
iw dev wlan0 link
```

**Fix:**
```bash
sudo ip link set wlan0 down
sudo ip link set wlan0 up
sudo modprobe -r aic8800_fdrv
sudo modprobe aic8800_fdrv
nmcli connection show
```

### Problem 5: Low disk space (> 90% used)

```bash
df -h
du -sh ~/* 2>/dev/null | sort -hr | head -20
du -sh /var/cache/apt/archives
```

**Fix:**
```bash
sudo apt clean
sudo apt autoremove
sudo journalctl --vacuum-time=7d
```

---

## Development-Scenario Guidance

### Scenario 1: AI inference — maximise NPU performance

```bash
# NPU frequency (target: 1008 MHz)
cat /sys/class/devfreq/3600000.npu/cur_freq

# NPU temperature (keep < 60°C)
cat /sys/class/thermal/thermal_zone5/temp | awk '{print $1/1000"°C"}'

# Available memory (recommend > 2 GB)
free -h | awk 'NR==2{print $7}'

# Set performance governor
echo performance | sudo tee /sys/class/devfreq/3600000.npu/governor
```

### Scenario 2: Low-power application

```bash
# CPU frequency (want minimum)
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq

# Use powersave governor
echo powersave | sudo tee /sys/devices/system/cpu/cpufreq/policy0/scaling_governor

# Reduce NPU frequency
echo userspace | sudo tee /sys/class/devfreq/3600000.npu/governor
```

### Scenario 3: Edge deployment — stable long-term operation

```bash
# Disk health
df -h
sudo smartctl -H /dev/mmcblk0 2>/dev/null

# Thermal
cat /sys/class/thermal/thermal_zone*/temp | awk '{print $1/1000"°C"}'

# Recent errors
sudo journalctl -p err -n 20
```

### Scenario 4: Real-time processing — minimise latency

```bash
# CPU governor
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor

# Interrupt load
cat /proc/interrupts | head -20

# Context switches
vmstat 1 5

# Set performance governor
echo performance | sudo tee /sys/devices/system/cpu/cpufreq/policy0/scaling_governor
```

### Scenario 5: High-concurrency service — maximise throughput

```bash
# File descriptor limit
ulimit -n

# Network connection summary
ss -s

# Memory pressure
free -h
vmstat 1
```

---

## Report Templates

```bash
# Daily quick check (~30 s)
~/npu_test/board_checkup.sh quick > ~/npu_test/daily_check.txt 2>&1

# Weekly full check (~5 min)
~/npu_test/board_checkup.sh all > ~/npu_test/weekly_check_$(date +%Y%m%d).txt 2>&1

# Performance benchmark (~10 min)
~/npu_test/board_checkup.sh perf > ~/npu_test/benchmark_$(date +%Y%m%d).txt 2>&1
```

---

## Useful Aliases

Add to `~/.bashrc`:

```bash
# Health check shortcuts
alias checkup='~/npu_test/board_checkup.sh quick'
alias checkall='~/npu_test/board_checkup.sh all'
alias checkperf='~/npu_test/board_checkup.sh perf'

# Hardware info
alias mycpu='lscpu | grep "CPU(s)"'
alias mymem='free -h'
alias mytemp='cat /sys/class/thermal/thermal_zone*/temp | awk "{print \$1/1000\"°C\"}"'
alias mynpu='ls -l /dev/vipcore && cat /sys/class/devfreq/3600000.npu/cur_freq | awk "{print \$1/1000000\" GHz\"}"'
alias mygpu='ls -l /dev/dri/renderD128'
alias myload='uptime'
alias mydisk='df -h'
alias mynet='ip addr show'
```

```bash
# Apply
source ~/.bashrc

# Usage
checkup    # quick check
mycpu      # CPU info
mymem      # memory info
mynpu      # NPU status
```

---

## FAQ

**Q: How do I schedule automatic health checks?**
```bash
crontab -e
# Run every day at 08:00
0 8 * * * ~/npu_test/board_checkup.sh quick > ~/npu_check/$(date +\%Y\%m\%d).txt 2>&1
```

**Q: How do I run health checks remotely?**
```bash
ssh radxa@<board-ip> "~/npu_test/board_checkup.sh quick"
```

**Q: How do I compare historical reports?**
```bash
ls -lt ~/npu_test/health_report_*
diff ~/npu_test/health_report_20250117.txt ~/npu_test/health_report_20250118.txt
```

---

## Health Check Checklists

### Daily
- [ ] CPU temperature < 60°C
- [ ] NPU frequency 1008 MHz
- [ ] Memory usage < 80%
- [ ] Disk usage < 90%
- [ ] System load < 2.0
- [ ] WiFi connected

### Weekly
- [ ] Full hardware scan
- [ ] Performance benchmark
- [ ] Log error review
- [ ] Disk health check
- [ ] Firmware update check

### Monthly
- [ ] Deep performance analysis
- [ ] Historical data comparison
- [ ] System update assessment
- [ ] Backup important data

---

## Related Documents

- `A7Z_hardware_reference.md` — Complete hardware specs
- `A7Z_NPU_complete_manual.md` — NPU development guide
- `board_checkup.sh` — Health check script

---
*Document version: v1.0 | Last updated: 2025-01-18 | Authors: Claude & user collaboration*
