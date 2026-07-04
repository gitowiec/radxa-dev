import cv2
pipeline = "v4l2src device=/dev/video1 ! video/x-raw,format=NV12,width=1920,height=1080 ! fakesink"
cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
if cap.isOpened():
    print("Success")
else:
    print("Failed")
