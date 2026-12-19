import cv2, math, socket, time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

ESP_IP, ESP_PORT = "192.168.1.106", 4210  # <-- paste NodeMCU IP
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
opts = vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path="hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO, num_hands=1
)
cap, state, t0, last_ts = cv2.VideoCapture(0), None, time.monotonic(), -1

with vision.HandLandmarker.create_from_options(opts) as detector:
    while cap.isOpened():
        ok, frame = cap.read()
        if not ok: break
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        ts = max(last_ts + 1, int((time.monotonic() - t0) * 1000))
        last_ts = ts
        res = detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)
        new_state = "OFF"
        if res.hand_landmarks:
            lm = res.hand_landmarks[0]  # 4=thumb tip, 8=index tip
            if math.hypot(lm[4].x - lm[8].x, lm[4].y - lm[8].y) < 0.05:
                new_state = "ON"
        if new_state != state:  # send only on change (no UDP spam)
            sock.sendto(new_state.encode(), (ESP_IP, ESP_PORT))
            state = new_state
        cv2.putText(frame, f"LED: {state}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
        cv2.imshow("Pinch -> Wi-Fi", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"): break
cap.release(); cv2.destroyAllWindows()