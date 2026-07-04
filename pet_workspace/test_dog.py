import serial
import time

try:
    s = serial.Serial('/dev/ttyAS0', 9600, timeout=1)
    print("Serial port opened:", s.name)

    commands = [b'@PAXIA#$', b'@LIZHENG#$', b'@YAOWEIBA#$']

    for cmd in commands:
        print(f"Sending command: {cmd}")
        s.write(cmd)
        time.sleep(3)

    s.close()
    print("Done!")
except Exception as e:
    print("Error:", e)
