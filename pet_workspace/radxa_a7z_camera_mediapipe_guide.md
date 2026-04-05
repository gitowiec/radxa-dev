# Radxa Cubie A7Z + IMX415 摄像头 + MediaPipe 完整配置指南

> **适用环境**：Radxa Cubie A7Z（全志 A733 芯片）、Radxa Camera 4K（IMX415 传感器）、Debian Bullseye、SSH 远程开发  
> **目标**：通过 SSH 无显示器环境，让 Python + MediaPipe 实时读取摄像头画面并做 AI 推理  
> **作者**：基于真实踩坑经历整理，覆盖所有隐藏陷阱

---

## 背景：为什么这块板子的摄像头这么难搞？

在普通 x86 电脑或树莓派上，插上 USB 摄像头，`cv2.VideoCapture(0)` 就能用。但全志芯片（Allwinner）的架构完全不同：

```
IMX415 传感器
    ↓ MIPI CSI 总线
全志 VIN 驱动（vin_v4l2 内核模块）
    ↓
全志 ISP 硬件（Image Signal Processor，闭源）
    ↓  ← 必须由 libAWIspApi.so 这个闭源库控制
/dev/video1（输出处理后的 NV12 图像）
    ↓
GStreamer（全志魔改版 v4l2src 插件）
    ↓
Python OpenCV（必须是厂商编译版，不能用 PyPI 通用版）
```

**核心矛盾**：整条链路中有两个"闭源黑盒"——ISP 固件库和魔改 GStreamer 插件，缺任何一环都无法出图。通用工具（标准 OpenCV、标准 GStreamer）对这条链路一无所知。

---

## 第一步：硬件连接与系统配置

### 1.1 摄像头物理连接

将 Radxa Camera 4K 的 FPC 排线插入板子的 MIPI CSI 接口。  
**注意排线方向**：金手指（触点面）朝向通常有标注，插反后设备节点存在但读不到数据。

### 1.2 启用摄像头设备树插件（必须做）

```bash
# 使用 Radxa 官方配置工具
sudo rsetup
```

进入 `Overlays` → `Manage overlays`，勾选 `Enable Radxa Camera 4K`，保存后**必须重启**：

```bash
sudo reboot
```

**为什么必须重启**：Device Tree Overlay 是启动时加载的硬件描述文件，修改后只有重启才能让内核重新初始化引脚和 MIPI 总线。

### 1.3 验证驱动已加载

重启后 SSH 连回板子，运行：

```bash
dmesg | grep -i imx415
```

**预期输出**（出现以下内容说明传感器驱动加载成功）：
```
[    x.xxxxxx] imx415_mipi: ...
```

如果没有任何输出，说明设备树没生效（重新检查 rsetup 配置并重启）。

```bash
ls -l /dev/video*
```

**预期输出**：
```
crw-rw----+ 1 root video 81, 0 ... /dev/video0
crw-rw----+ 1 root video 81, 1 ... /dev/video1
crw-rw----+ 1 root video 81, 2 ... /dev/video4
crw-rw----+ 1 root video 81, 3 ... /dev/video5
```

在全志芯片上，`/dev/video1` 是 ISP 经过处理后的主输出节点（YUV 格式，适合 AI 使用）。`/dev/video0` 是 ISP 的另一路，`video4/5` 通常是底层 RAW 传感器节点。

---

## 第二步：安装系统级依赖

### 2.1 安装全志 ISP 闭源固件库（最关键的一步）

这是整个踩坑过程中最隐蔽的问题。全志魔改的 GStreamer v4l2src 插件在运行时动态加载 `libAWIspApi.so`，如果这个库不存在，GStreamer 会报：

```
Failed to load plugin 'libgstvideo4linux2.so': libAWIspApi.so: cannot open shared object file
WARNING: erroneous pipeline: no element "v4l2src"
```

注意：报错说 `no element "v4l2src"`，但实际原因是底层库缺失，而不是插件本身没装——这是一个误导性的错误信息。

**查找正确的包名**：

```bash
sudo apt install apt-file -y
sudo apt-file update
apt-file search libAWIspApi.so
```

**预期输出**：
```
libAWIspApi-isp-601-arm64: /usr/lib/aarch64-linux-gnu/libAWIspApi.so
libAWIspApi-isp-602-arm64: /usr/lib/aarch64-linux-gnu/libAWIspApi.so
```

601 和 602 对应全志不同代的 ISP 硬核。A733 芯片使用 ISP602。

**安装**（注意：Debian 包名必须全小写）：

```bash
sudo apt install libawispapi-isp-602-arm64 -y
```

**为什么不能两个都装**：601 和 602 都会安装到同一路径，会产生文件冲突。

### 2.2 安装系统级 OpenCV 和 GStreamer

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

**为什么用 apt 装 OpenCV 而不是 pip**：PyPI 上的 `opencv-python` 是为通用 x86/ARM 环境编译的，内置了标准 GStreamer 运行时，**看不到** Radxa/全志定制的 GStreamer 插件。必须使用 Radxa 官方源提供的 `python3-opencv`，它链接了正确的系统 GStreamer 库。

### 2.3 刷新动态库缓存

```bash
sudo ldconfig
```

### 2.4 清除 GStreamer 插件黑名单缓存

GStreamer 有一个重要机制：当某个插件加载失败时，它会把这个插件记入黑名单缓存。即使之后把缺失的库装上了，只要缓存没清，GStreamer 还是会跳过这个插件。

```bash
rm -rf ~/.cache/gstreamer-1.0/
```

---

## 第三步：底层验证（先不用 Python）

在写任何 Python 代码之前，先用原生工具验证链路，可以避免把驱动问题误判为代码问题。

### 3.1 验证 GStreamer 能识别 v4l2src

```bash
gst-inspect-1.0 v4l2src 2>&1 | head -5
```

**预期输出**（有内容说明插件正常）：
```
Factory Details:
  Rank                     primary (256)
  Long-name                Video (video4linux2) Source
```

如果仍然报 `No such element or plugin 'v4l2src'`，说明 ISP 库或 GStreamer 缓存问题未解决。

### 3.2 用 gst-launch 测试出图（不需要显示器）

`fakesink` 是 GStreamer 的"黑洞"——它接收数据但不显示，适合在 SSH 无显示器环境下验证数据流。

```bash
gst-launch-1.0 v4l2src device=/dev/video1 en-awisp=1 en-largemode=1 ! \
  video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 ! \
  fakesink
```

**参数说明**：
- `en-awisp=1`：告诉全志魔改版 v4l2src 启用 Allwinner ISP，让 ISP 硬件接管图像处理
- `en-largemode=1`：启用 ISP 的大分辨率模式，允许 4K→1080P 硬件缩放
- `fakesink`：丢弃数据不显示（SSH 环境下不能用 `xvimagesink` 弹窗）

**预期输出**（出现以下内容并持续运行说明成功）：
```
Setting pipeline to PLAYING ...
[ISP]>>>>>>>>>>>>>>>>>>>> ISP VERSION INFO <<<<<<<<<<<<<<<<<<<
IPCORE: ISP602
[ISP]find imx415_mipi_3840_2160_30_0 [imx415_mipi_3840_2160_isp_cfg] isp config
```

按 `Ctrl+C` 停止。出现 `IPCORE: ISP602` 说明硬件 ISP 已经接管了摄像头。

那些 `[ISP_WARN]` 和 `[ISP_ERR]` 日志（比如无法保存 bin 文件、温度读取失败）是全志底层的常规噪音，**不影响出图**，直接忽略。

---

## 第四步：建立 Python 开发环境

### 4.1 安装 uv（现代 Python 包管理器）

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
# 永久生效
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

### 4.2 创建虚拟环境

关键参数 `--system-site-packages`：允许虚拟环境访问系统级的 `python3-opencv`（即 apt 装的带 GStreamer 版本）。

```bash
mkdir ~/my_project && cd ~/my_project
uv venv --system-site-packages
source .venv/bin/activate
```

### 4.3 安装 AI 推理依赖

**只安装 mediapipe 和 pyserial，不要装 opencv-python**：

```bash
export UV_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"  # 国内加速
uv pip install mediapipe pyserial "numpy<2"
```

**为什么 numpy 要锁定 `<2`**：系统的 `python3-opencv 4.5.1` 是用 NumPy 1.x ABI 编译的，如果 NumPy 升级到 2.0，导入 cv2 时会报 `_ARRAY_API not found`。

**为什么不装 opencv-python**：如果装了，pip 版的 cv2 会覆盖系统版，导致 GStreamer 管道失效。

### 4.4 验证 OpenCV 来源和 GStreamer 支持

```bash
python3 -c "import cv2; print(cv2.__version__, cv2.__file__)"
# 预期：4.5.1  /usr/lib/python3/dist-packages/cv2.cpython-39-aarch64-linux-gnu.so
# 路径必须是 /usr/lib/... 而不是 .venv/...

python3 -c "import cv2; print('GStreamer支持:', 'GStreamer' in cv2.getBuildInformation())"
# 预期：GStreamer支持: True
```

---

## 第五步：Python 摄像头测试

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
    print("❌ 管道打开失败")
else:
    print("✅ 管道打开成功，正在读取画面...")
    for _ in range(10):  # 丢弃前10帧，让ISP自动曝光稳定
        cap.read()
    ret, frame = cap.read()
    if ret:
        cv2.imwrite("test.jpg", frame)
        print(f"🎉 出图成功！分辨率: {frame.shape[1]}x{frame.shape[0]}")
    cap.release()
```

```bash
python3 test_camera.py
```

用 SCP 或 VSCode Remote-SSH 把 `test.jpg` 拷到本地查看。

---

## 第六步：接入 MediaPipe 做 AI 推理

```python
# ai_core.py
import cv2
import mediapipe as mp
import time
import math

# 初始化 MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def detect_smile(landmarks):
    """通过嘴角宽高比判断微笑"""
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
        print("❌ 管道打开失败")
        return

    print("✅ 摄像头已开启，开始推理...\n")
    fps_start = time.time()
    fps_counter = 0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            # 缩小到 640x360 再给 MediaPipe，大幅节省 CPU
            # MediaPipe 内部模型输入尺寸很小，传 1080p 纯属浪费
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
        print("\n🛑 退出")
    finally:
        cap.release()
        face_mesh.close()

if __name__ == "__main__":
    main()
```

```bash
python3 ai_core.py
```

对着摄像头，终端会每秒打印 FPS 和表情状态。

---

## 常见错误速查表

| 错误信息 | 原因 | 解决方法 |
|---------|------|---------|
| `no element "v4l2src"` | `libAWIspApi.so` 缺失 | `sudo apt install libawispapi-isp-602-arm64 -y` |
| `no property "en-awisp"` | 用的是标准 GStreamer，不是全志魔改版 | 检查 GStreamer 插件来源，重装 `gstreamer1.0-plugins-good` 从 Radxa 源 |
| `VIDIOC_REQBUFS returned -1 (Invalid argument)` | ISP 库缺失，底层无法分配缓冲区 | 同上，安装 ISP 库 |
| `select() timeout` | 标准 V4L2 直接调用，没有经过 ISP | 必须走 GStreamer 管道，不能用 `cv2.VideoCapture(1, cv2.CAP_V4L2)` |
| `_ARRAY_API not found` | NumPy 2.x 与旧版 OpenCV 不兼容 | `uv pip install "numpy<2"` |
| `GStreamer支持: False` | venv 里有 PyPI 版 opencv-python 覆盖了系统版 | `uv pip uninstall opencv-python opencv-contrib-python` |
| 图像颜色异常（偏紫/绿条纹） | NV12 输出的 stride 与 videoconvert 不匹配 | 在管道中添加 `videoscale` 或指定 `pixel-aspect-ratio` |
| FPS 只有 4~5 | 正常，CPU 纯软件跑 FaceMesh 的瓶颈 | 降低输入分辨率到 640x360（已在代码中实现） |

---

## 关键原理总结

### 为什么不能用 `cv2.VideoCapture(1)` 直接调用？

全志 VIN 驱动需要 ISP 库来控制曝光、白平衡等参数。没有 ISP 初始化的情况下，即使设备节点存在，调用 `VIDIOC_REQBUFS`（请求缓冲区）也会直接被内核拒绝，返回 `Invalid argument`。必须通过全志魔改的 GStreamer v4l2src（它在内部调用 ISP API）才能正确初始化硬件。

### 为什么 PyPI 的 opencv-python 不行？

PyPI 版 OpenCV 打包时内嵌了自己的 GStreamer 插件集（通用版），在运行时优先使用自己内嵌的，而不是系统的。系统里全志魔改的 `libgstvideo4linux2.so` 对 PyPI 版 OpenCV 完全不可见。

### 为什么要先用 gst-launch 验证再用 Python？

`gst-launch` 直接使用系统 GStreamer，排除了 Python/OpenCV 这一层的变量。如果 `gst-launch` 能跑通但 Python 不行，问题一定在 OpenCV 的 GStreamer 后端；如果 `gst-launch` 本身不行，问题在系统 GStreamer 层，跟 Python 无关。这种分层排错是嵌入式开发的标准方法。

---

## 后续扩展方向

- **串口通信**：在表情检测到特定状态时，通过 `pyserial` 向 STM32 发送指令
- **帧率优化**：将输入分辨率改为 `640x480`，可以提升到 8~10 FPS
- **NPU 加速**：使用全志 NPU SDK 将模型转换为 `.nb` 格式，在 VeriSilicon NPU 上推理
- **图像色彩修复**：NV12 stride 对齐问题可通过在管道中加入 `videoscale` 元素解决
