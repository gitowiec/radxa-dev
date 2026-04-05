import cv2
import time

print("🚀 导师终极版：强行挂载全志 ISP 硬件引擎，准备唤醒 IMX415...")

# 策略1：官方原生的 4K 模式 (带 en-awisp 和 en-largemode)
# OpenCV 会读取 4K 画面，但为了不卡死 CPU，后续交给 MediaPipe 时我们会把它缩小
pipeline_4k = (
    "v4l2src device=/dev/video1 en-awisp=1 en-largemode=1 ! "
    "video/x-raw,format=NV12,width=3840,height=2160,framerate=24/1 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

# 策略2：尝试硬件直出的 1080P 模式
pipeline_1080p = (
    "v4l2src device=/dev/video1 en-awisp=1 ! "
    "video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 ! "
    "videoconvert ! video/x-raw,format=BGR ! "
    "appsink drop=true sync=false"
)

pipelines =[
    ("【4K原生 ISP 模式】", pipeline_4k),
    ("【1080P 缩放 ISP 模式】", pipeline_1080p)
]

for name, pipeline in pipelines:
    print(f"\n👉 正在尝试管道: {name}")
    print(f"   [管道内容]: {pipeline}")
    
    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
    
    if cap.isOpened():
        print("   [+] 奇迹发生！成功跨越底层驱动限制，ISP 引擎已启动！")
        print("   [+] 正在让摄像头预热测光 (等待2秒)...")
        # 丢弃前 15 帧，让硬件 ISP 把曝光和白平衡调准
        for _ in range(15):
            cap.read()
            time.sleep(0.1)
            
        ret, frame = cap.read()
        if ret:
            h, w = frame.shape[:2]
            print(f"\n🎉 🥳 太牛了！出图成功！画面真实分辨率: {w}x{h}")
            cv2.imwrite("final_victory.jpg", frame)
            print("💾 胜利的果实已保存为 final_victory.jpg ！")
            cap.release()
            
            print("\n🎓 导师批示：直接把你刚才成功的这个 pipeline 字符串，")
            print("   贴到 ai_pet_core.py 里面替换掉 cv2.VideoCapture(1)，")
            print("   你的桌宠大脑就彻底成型了！")
            exit(0)
        else:
            print("   ❌ 管道通了，但画面帧全黑。")
        cap.release()
    else:
        print("   ❌ 管道被拒绝。")

print("\n😭 如果到这里还不行，请重启板子 (sudo reboot)，让刚装的 ISP 库生效，再运行一次！")
