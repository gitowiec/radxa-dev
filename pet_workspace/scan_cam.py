import cv2

print("📸 开始全自动扫描可用摄像头节点...")

# 根据你板子的情况，遍历 0, 1, 4, 5
for i in [0, 1, 4, 5]:
    print(f"\n👉 正在尝试打开摄像头索引: {i} (/dev/video{i})...")
    
    # 直接传整数，不带其他花里胡哨的参数
    cap = cv2.VideoCapture(i)
    
    if cap.isOpened():
        print(f"   [+] 节点 {i} 可以打开！正在尝试读取画面...")
        # 丢弃前几帧（让摄像头适应光线）
        for _ in range(5):
            cap.read()
            
        ret, frame = cap.read()
        if ret:
            print(f"   🎉 成功！！！节点 {i} 完美出图！")
            print(f"   📏 画面分辨率: {frame.shape[1]}x{frame.shape[0]}")
            cv2.imwrite(f"success_cam_{i}.jpg", frame)
            print(f"   💾 已保存测试照片: success_cam_{i}.jpg")
            cap.release()
            
            print(f"\n✅ 结论：请去修改 ai_pet_core.py，把 cam_id 改成 {i} 即可！")
            exit(0)
        else:
            print(f"   ⚠️ 节点 {i} 能打开，但读不到画面 (可能是ISP节点或没有数据流入)。")
        
        cap.release()
    else:
        print(f"   ❌ 节点 {i} 拒绝访问或打开失败。")

print("\n😭 扫描完毕，所有节点都读不到画面。")
print("👉 请检查：1. 勾选摄像头配置后是否重启了板子？ 2. 摄像头的排线金手指是否插反了？")
