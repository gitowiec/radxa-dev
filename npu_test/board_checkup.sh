#!/bin/bash

# Radxa Cubie A7Z board health-check script
# Version: v1.0
# Authors: Claude & user collaboration
# Date: 2025-01-18

# Colour definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Colour

print_title() {
    echo -e "\n${CYAN}========================================${NC}"
    echo -e "${CYAN}$1${NC}"
    echo -e "${CYAN}========================================${NC}\n"
}

print_ok() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_fail() {
    echo -e "${RED}❌ $1${NC}"
}

print_warn() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Quick health check
quick_checkup() {
    clear
    echo -e "${PURPLE}"
    cat << "EOF"
╔═══════════════════════════════════════════╗
║   Radxa Cubie A7Z Quick Health Report     ║
║   Version: v1.0                          ║
║   Date: $(date +%Y-%m-%d)               ║
╚═══════════════════════════════════════════╝
EOF
    echo -e "${NC}"

    print_title "1. Core Hardware"

    # CPU check
    cpu_cores=$(nproc)
    if [ "$cpu_cores" -eq 8 ]; then
        print_ok "CPU: 8 cores (2×A76 + 6×A55)"
    else
        print_fail "CPU: unexpected core count ($cpu_cores)"
    fi

    # Memory check
    mem_total=$(free -m | awk 'NR==2{print $2}')
    mem_avail=$(free -m | awk 'NR==2{print $7}')
    if [ "$mem_total" -gt 7000 ]; then
        print_ok "Memory: ${mem_avail}MB / ${mem_total}MB available"
    else
        print_warn "Memory: ${mem_avail}MB / ${mem_total}MB (may be insufficient)"
    fi

    # Storage check
    root_avail=$(df -h / | awk 'NR==2{print $4}')
    root_used=$(df -h / | awk 'NR==2{print $5}' | sed 's/%//')
    if [ "$root_used" -lt 80 ]; then
        print_ok "Storage: ${root_avail} free (${root_used}% used)"
    else
        print_warn "Storage: ${root_avail} free (${root_used}% used — low space)"
    fi

    print_title "2. AI Accelerators"

    # NPU check
    if [ -e /dev/vipcore ]; then
        print_ok "NPU device: /dev/vipcore present"
        npu_freq_raw=$(cat /sys/class/devfreq/3600000.npu/cur_freq 2>/dev/null)
        npu_freq=$(awk "BEGIN {printf \"%.3f GHz\", $npu_freq_raw/1000000000}")
        print_info "NPU frequency: $npu_freq"
        lsmod | grep -q vipcore && print_ok "NPU driver: vipcore loaded" || print_fail "NPU driver: not loaded"
    else
        print_fail "NPU device: not present"
    fi

    # GPU check
    if [ -e /dev/dri/renderD128 ]; then
        print_ok "GPU device: /dev/dri/renderD128 present"
    else
        print_fail "GPU device: not present"
    fi

    print_title "3. Network"

    # WiFi check
    if ip link show wlan0 &>/dev/null; then
        wifi_status=$(ip link show wlan0 | grep -o "state [A-Z]*" | cut -d' ' -f2)
        if [ "$wifi_status" = "UP" ]; then
            print_ok "WiFi: wlan0 up"
        else
            print_warn "WiFi: wlan0 down"
        fi
    else
        print_fail "WiFi: wlan0 not found"
    fi

    # Bluetooth check
    if lsmod | grep -q bluetooth; then
        print_ok "Bluetooth: driver loaded"
    else
        print_fail "Bluetooth: driver not loaded"
    fi

    print_title "4. Thermal Management"

    # Temperature checks
    cpu_temp=$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null | awk '{print $1/1000}')
    npu_temp=$(cat /sys/class/thermal/thermal_zone5/temp 2>/dev/null | awk '{print $1/1000}')

    if awk -v temp="$cpu_temp" 'BEGIN {exit !(temp < 60)}'; then
        print_ok "CPU temperature: ${cpu_temp}°C (normal)"
    else
        print_warn "CPU temperature: ${cpu_temp}°C (high)"
    fi

    if awk -v temp="$npu_temp" 'BEGIN {exit !(temp < 60)}'; then
        print_ok "NPU temperature: ${npu_temp}°C (normal)"
    else
        print_warn "NPU temperature: ${npu_temp}°C (high)"
    fi

    # Fan check
    for d in /sys/class/hwmon/hwmon*; do
        if [ "$(cat $d/name 2>/dev/null)" = "pwmfan" ]; then
            pwm=$(cat $d/pwm1 2>/dev/null)
            if [ "$pwm" -gt 0 ]; then
                print_ok "Fan: running (PWM=$pwm)"
            else
                print_info "Fan: idle (PWM=$pwm)"
            fi
            break
        fi
    done

    print_title "5. System Status"

    # Kernel version
    kernel_ver=$(uname -r)
    print_info "Kernel: $kernel_ver"

    # System load
    load_avg=$(uptime | awk -F'load average:' '{print $2}')
    load_1min=$(echo $load_avg | awk '{print $1}')
    if awk -v load="$load_1min" 'BEGIN {exit !(load < 2.0)}'; then
        print_ok "System load: $load_avg (normal)"
    else
        print_warn "System load: $load_avg (high)"
    fi

    # Swap usage
    swap_used=$(free | awk 'NR==3{printf "%.0f", ($3/$2)*100}')
    if awk -v swap="$swap_used" 'BEGIN {exit !(swap < 10)}'; then
        print_info "Swap usage: ${swap_used}% (normal)"
    else
        print_warn "Swap usage: ${swap_used}% (elevated)"
    fi

    echo ""
    echo -e "${GREEN}Health check complete!${NC}"
    echo ""
}

# Detailed hardware info
detailed_checkup() {
    print_title "🔍 Detailed Hardware Information"

    echo -e "${BLUE}=== CPU ===${NC}"
    lscpu | grep -E "Architecture|CPU\(s\)|Thread|Core|Model name|CPU MHz|CPU max"
    echo ""

    echo -e "${BLUE}=== Memory ===${NC}"
    free -h
    echo ""

    echo -e "${BLUE}=== Storage ===${NC}"
    df -h
    echo ""
    lsblk
    echo ""

    echo -e "${BLUE}=== NPU ===${NC}"
    echo "Device node: $(ls -l /dev/vipcore 2>/dev/null || echo 'not present')"
    echo "Driver status: $(lsmod | grep vipcore || echo 'not loaded')"
    echo "Current frequency: $(cat /sys/class/devfreq/3600000.npu/cur_freq 2>/dev/null | awk '{print $1/1000000" MHz"}')"
    echo "Frequency range: $(cat /sys/class/devfreq/3600000.npu/min_freq 2>/dev/null | awk '{print $1/1000000" MHz"}') - $(cat /sys/class/devfreq/3600000.npu/max_freq 2>/dev/null | awk '{print $1/1000000" MHz"}')"
    echo ""

    echo -e "${BLUE}=== GPU ===${NC}"
    ls -l /dev/dri/*
    echo ""

    echo -e "${BLUE}=== Temperatures ===${NC}"
    for zone in /sys/class/thermal/thermal_zone*; do
        type=$(cat $zone/type 2>/dev/null)
        temp=$(cat $zone/temp 2>/dev/null | awk '{print $1/1000"°C"}')
        printf "%-20s: %s\n" "$type" "$temp"
    done
    echo ""

    echo -e "${BLUE}=== Network Interfaces ===${NC}"
    ip link show
    echo ""

    echo -e "${BLUE}=== USB Devices ===${NC}"
    lsusb
    echo ""

    echo -e "${BLUE}=== Kernel Modules (top 20) ===${NC}"
    lsmod | head -20
    echo ""
}

# Performance benchmark
performance_test() {
    print_title "⚡ Performance Benchmark"

    echo -e "${YELLOW}Warning: this test consumes system resources and takes ~1-2 minutes${NC}"
    read -p "Continue? (y/N): " choice
    if [ "$choice" != "y" ] && [ "$choice" != "Y" ]; then
        echo "Cancelled"
        return
    fi

    echo -e "${BLUE}=== CPU Performance ===${NC}"
    echo "Running single-core compute test..."
    start_time=$(date +%s.%N)
    for i in {1..100000}; do
        echo "scale=20; 4*a(1)" | bc -l > /dev/null
    done
    end_time=$(date +%s.%N)
    cpu_time=$(awk "BEGIN {printf \"%.2f\", $end_time - $start_time}")
    echo "CPU compute time: ${cpu_time} s"
    echo ""

    echo -e "${BLUE}=== Memory Performance ===${NC}"
    echo "Testing read/write speed..."
    mem_speed=$(dd if=/dev/zero of=/tmp/memtest bs=1M count=100 2>&1 | grep copied | awk '{print $11}')
    rm -f /tmp/memtest
    echo "Memory write speed: $mem_speed"
    echo ""

    echo -e "${BLUE}=== Storage Performance ===${NC}"
    echo "Testing sequential read..."
    disk_read=$(hdparm -t /dev/mmcblk0 2>&1 | grep -oP "Timing buffered disk reads: \K[0-9.]* MB/sec" || echo "N/A")
    echo "Disk read speed: $disk_read"
    echo ""

    echo -e "${BLUE}=== NPU Performance ===${NC}"
    if [ -x ~/npu_test/ai-sdk/examples/vpm_run/vpm_run ]; then
        echo "Running ResNet50 inference benchmark..."
        cd ~/npu_test/ai-sdk/examples/vpm_run
        export LD_LIBRARY_PATH=/home/radxa/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/
        npu_time=$(./vpm_run -s sample_resnet50.txt -l 10 -b 1 2>&1 | grep "profile inference time" | awk '{print $4/1000" ms"}')
        echo "NPU inference time: $npu_time"
    else
        echo "NPU tool not found, skipping"
    fi
    echo ""

    echo -e "${GREEN}Benchmark complete!${NC}"
}

# Development environment check
dev_env_check() {
    print_title "🛠️ Development Environment"

    echo -e "${BLUE}=== Build Tools ===${NC}"
    which gcc && echo "GCC: $(gcc --version | head -1)" || echo "GCC: not installed"
    which g++ && echo "G++: $(g++ --version | head -1)" || echo "G++: not installed"
    which make && echo "Make: $(make --version | head -1)" || echo "Make: not installed"
    echo ""

    echo -e "${BLUE}=== Python Environment ===${NC}"
    python3 --version
    echo "Installed packages:"
    pip3 list 2>/dev/null | grep -E "numpy|opencv|pillow" || echo "  (none found)"
    echo ""

    echo -e "${BLUE}=== NPU SDK ===${NC}"
    if [ -d ~/npu_test/ai-sdk ]; then
        echo "SDK path: ~/npu_test/ai-sdk"
        if [ -x ~/npu_test/ai-sdk/examples/vpm_run/vpm_run ]; then
            echo "vpm_run: compiled"
        else
            echo "vpm_run: not compiled"
        fi
    else
        echo "SDK: not installed"
    fi
    echo ""

    echo -e "${BLUE}=== Library Path ===${NC}"
    echo "LD_LIBRARY_PATH: $LD_LIBRARY_PATH"
    echo ""
}

# Diagnostic mode
diagnosis_mode() {
    print_title "🔧 Diagnostics"

    echo -e "${BLUE}=== Common Issues ===${NC}"

    # NPU library path
    if echo "$LD_LIBRARY_PATH" | grep -q viplite; then
        print_ok "NPU library path is set"
    else
        print_fail "NPU library path not set"
        echo "   Fix: export LD_LIBRARY_PATH=\$LD_LIBRARY_PATH:~/npu_test/ai-sdk/viplite-tina/lib/aarch64-none-linux-gnu/v2.0/"
    fi

    # NPU device permissions
    if [ -r /dev/vipcore ] && [ -w /dev/vipcore ]; then
        print_ok "NPU device permissions OK"
    else
        print_warn "NPU device permissions incorrect"
        ls -l /dev/vipcore
    fi

    # Disk space
    disk_used=$(df / | awk 'NR==2{print $5}' | sed 's/%//')
    if [ "$disk_used" -gt 90 ]; then
        print_fail "Disk space critically low"
        df -h /
    else
        print_ok "Disk space OK"
    fi

    # Memory pressure
    mem_percent=$(free | awk 'NR==2{printf "%.0f", ($3/$2)*100}')
    if [ "$mem_percent" -gt 90 ]; then
        print_fail "Memory usage critically high (${mem_percent}%)"
        free -h
    else
        print_ok "Memory usage OK (${mem_percent}%)"
    fi

    # Temperature
    cpu_temp=$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null | awk '{print $1/1000}')
    if [ $(echo "$cpu_temp > 80" | bc 2>/dev/null || echo 0) -eq 1 ]; then
        print_fail "CPU temperature critically high (${cpu_temp}°C)"
    else
        print_ok "CPU temperature OK (${cpu_temp}°C)"
    fi

    echo ""
}

# Generate health report
generate_report() {
    report_file="~/npu_test/health_report_$(date +%Y%m%d_%H%M%S).txt"
    report_file=$(eval echo $report_file)

    print_title "📄 Generating Health Report"

    {
        echo "========================================="
        echo "   Radxa Cubie A7Z Health Report"
        echo "   Generated: $(date)"
        echo "========================================="
        echo ""

        echo "=== System ==="
        uname -a
        echo ""

        echo "=== Hardware ==="
        echo "CPU: $(nproc) cores"
        echo "Memory: $(free -h | awk 'NR==2{print $2}')"
        echo "Storage: $(df -h / | awk 'NR==2{print $2}')"
        echo ""

        echo "=== Current Status ==="
        echo "CPU temperature: $(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null | awk '{print $1/1000"°C"}')"
        echo "NPU temperature: $(cat /sys/class/thermal/thermal_zone5/temp 2>/dev/null | awk '{print $1/1000"°C"}')"
        echo "System load: $(uptime | awk -F'load average:' '{print $2}')"
        echo "Memory usage: $(free | awk 'NR==2{printf "%.0f%%", ($3/$2)*100}')"
        echo "Storage usage: $(df / | awk 'NR==2{print $5}')"
        echo ""

        echo "=== Device Status ==="
        ls -l /dev/vipcore 2>/dev/null || echo "NPU: not present"
        ls -l /dev/dri/renderD128 2>/dev/null || echo "GPU: not present"
        ip link show wlan0 2>/dev/null | grep -q "state UP" && echo "WiFi: up" || echo "WiFi: down"
        lsmod | grep -q bluetooth && echo "Bluetooth: loaded" || echo "Bluetooth: not loaded"
        echo ""

        echo "=== Loaded Modules (top 20) ==="
        lsmod | head -20
        echo ""

    } > "$report_file"

    print_ok "Report saved to: $report_file"
    echo ""
}

# Main menu
show_menu() {
    echo ""
    echo -e "${PURPLE}╔═══════════════════════════════════════════╗${NC}"
    echo -e "${PURPLE}║     Radxa Cubie A7Z Health Check Tool     ║${NC}"
    echo -e "${PURPLE}╚═══════════════════════════════════════════╝${NC}"
    echo ""
    echo "  1. Quick check (recommended)"
    echo "  2. Detailed hardware info"
    echo "  3. Performance benchmark"
    echo "  4. Development environment check"
    echo "  5. Diagnostics"
    echo "  6. Generate health report"
    echo "  7. Run all checks"
    echo "  0. Exit"
    echo ""
}

# Run all checks
run_all() {
    quick_checkup
    read -p "Press Enter to continue..."
    detailed_checkup
    read -p "Press Enter to continue..."
    dev_env_check
    read -p "Press Enter to continue..."
    diagnosis_mode
    read -p "Press Enter to continue..."
    generate_report
}

# Entry point
main() {
    if [ $# -eq 0 ]; then
        # Interactive mode
        while true; do
            show_menu
            read -p "Select [0-7]: " choice
            case $choice in
                1) quick_checkup ;;
                2) detailed_checkup ;;
                3) performance_test ;;
                4) dev_env_check ;;
                5) diagnosis_mode ;;
                6) generate_report ;;
                7) run_all ;;
                0) echo "Exiting"; exit 0 ;;
                *) echo -e "${RED}Invalid selection${NC}" ;;
            esac
            read -p "Press Enter to continue..."
            clear
        done
    else
        # Command-line mode
        case "$1" in
            quick|q) quick_checkup ;;
            detail|d) detailed_checkup ;;
            perf|p) performance_test ;;
            dev|e) dev_env_check ;;
            diag) diagnosis_mode ;;
            report|r) generate_report ;;
            all|a) run_all ;;
            *) echo "Usage: $0 [quick|detail|perf|dev|diag|report|all]" ;;
        esac
    fi
}

main "$@"
