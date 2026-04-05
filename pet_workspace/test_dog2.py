import serial
import time

try:
    s = serial.Serial('/dev/ttyAS0', 9600, timeout=1)
    print("串口打开成功: /dev/ttyAS0 (9600 baud)")
    
    # 1. 完美复刻天问代码里的 _E5_8F_82_E6_95_B0_E8_B0_83_E6_95_B4() 初始化参数
    print("正在发送开机初始化参数...")
    s.write(b'%1+1;1+9#`')
    time.sleep(0.1)
    s.write(b'%+2+0+0.0#*')
    time.sleep(0.1)
    s.write(b'%+0+0+0.0#^')
    time.sleep(0.1)
    s.write(b'%0+0-0.0#-')
    time.sleep(0.5)

    # 2. 发送唤醒指令
    print("发送唤醒指令: @ZAI#$")
    s.write(b'@ZAI#$')
    time.sleep(1)
    
    # 3. 循环发送动作指令
    print("开始发送动作，请注意观察机器狗...")
    for i in range(5):
        print(f"[{i+1}/5] 发送: 趴下")
        s.write(b'@PAXIA#$')
        time.sleep(3)
        
        print(f"[{i+1}/5] 发送: 立正")
        s.write(b'@LIZHENG#$')
        time.sleep(3)

    s.close()
    print("测试结束！")
except Exception as e:
    print("报错:", e)
