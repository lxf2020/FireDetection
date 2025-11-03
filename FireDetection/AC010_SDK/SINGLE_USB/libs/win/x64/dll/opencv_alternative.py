
import cv2

# 尝试不同的设备ID
for device_id in range(5):
    cap = cv2.VideoCapture(device_id, cv2.CAP_DSHOW)
    if cap.isOpened():
        print(f"找到摄像头设备 ID: {device_id}")
        try:
            ret, frame = cap.read()
            if ret:
                print(f"成功读取帧，分辨率: {frame.shape}")
                cv2.imshow('AC010 Camera', frame)
                cv2.waitKey(3000)  # 显示3秒
        finally:
            cap.release()
            cv2.destroyAllWindows()

print("请尝试不同的设备ID或使用cap = cv2.VideoCapture(device_id, cv2.CAP_ANY)")
