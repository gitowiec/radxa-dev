import cv2
import time

print("🚀 正在通过带【强制格式协商】的 GStreamer 管道唤醒摄像头...")

# 策略1：强制 1080P NV12 格式 (最适合 AI 跑帧率的模式)
pipeline_1080p = (
    "v4l2src device=/dev/video1 ! "
    "video/x-raw,format=NV12,width=1920,height=1080 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

# 策略2：强制 4K NV12 格式 (IMX415 原生分辨率)
pipeline_4k = (
    "v4l2src device=/dev/video1 ! "
    "video/x-raw,format=NV12,width=3840,height=2160 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

# 策略3：尝试 video0 (有时全志会把缩放后的流放在 video0)
pipeline_video0 = (
    "v4l2src device=/dev/video0 ! "
    "video/x-raw,format=NV12,width=1920,height=1080 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

pipelines =[
    ("【1080P 模式 - video1】", pipeline_1080p),
    ("【4K原生 模式 - video1】", pipeline_4k),
    ("【1080P 模式 - video0】", pipeline_video0)
]

success = False

for pipe_name, pipeline in pipelines:
    print(f"\n👉 正在尝试管道: {pipe_name} ...")
    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
    
    if cap.isOpened():
        print("   [+] 管道打通！正在预热 ISP 测光...")
        # 丢弃前 15 帧，让 ISP 的自动曝光(AE)稳定下来
        for _ in range(15):
            cap.read()
            time.sleep(0.05)
            
        ret, frame = cap.read()
        if ret:
            h, w = frame.shape[:2]
            print(f"   🎉 🥳 太牛了！出图成功！画面分辨率: {w}x{h}")
            filename = f"success_gst_{w}x{h}.jpg"
            cv2.imwrite(filename, frame)
            print(f"   💾 照片已保存为 {filename}，快拷出来看看！")
            success = True
            cap.release()
            break
        else:
            print("   ❌ 管道虽然通了，但读不到帧。")
        cap.release()
    else:
        print("   ❌ 管道协商失败，被驱动拒绝。")

if not success:
    print("\n😭 所有常规分辨率均遭拒绝。请向导师汇报，我们需要动用底层调试工具！")
else:
    print("\n✅ 胜利！请将成功的 pipeline 字符串复制到你的 MediaPipe 核心代码中！")
