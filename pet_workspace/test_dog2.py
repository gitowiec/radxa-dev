import serial
import time

try:
    s = serial.Serial('/dev/ttyAS0', 9600, timeout=1)
    print("Serial port opened: /dev/ttyAS0 (9600 baud)")

    # 1. Replicate the parameter initialisation from the robot dog firmware
    print("Sending startup init parameters...")
    s.write(b'%1+1;1+9#`')
    time.sleep(0.1)
    s.write(b'%+2+0+0.0#*')
    time.sleep(0.1)
    s.write(b'%+0+0+0.0#^')
    time.sleep(0.1)
    s.write(b'%0+0-0.0#-')
    time.sleep(0.5)

    # 2. Send wake-up command
    print("Sending wake-up command: @ZAI#$")
    s.write(b'@ZAI#$')
    time.sleep(1)

    # 3. Loop through motion commands
    print("Sending motion commands — watch the robot dog...")
    for i in range(5):
        print(f"[{i+1}/5] Sending: sit down")
        s.write(b'@PAXIA#$')
        time.sleep(3)

        print(f"[{i+1}/5] Sending: stand at attention")
        s.write(b'@LIZHENG#$')
        time.sleep(3)

    s.close()
    print("Test complete!")
except Exception as e:
    print("Error:", e)
