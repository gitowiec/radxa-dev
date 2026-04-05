import serial
import time

try:
    s = serial.Serial('/dev/ttyAS0', 9600, timeout=1)
    print("串口打开成功:", s.name)
    
    commands =[b'@PAXIA#$', b'@LIZHENG#$', b'@YAOWEIBA#$']
    
    for cmd in commands:
        print(f"发送指令: {cmd}")
        s.write(cmd)
        time.sleep(3)
        
    s.close()
    print("发送完毕！")
except Exception as e:
    print("报错:", e)
