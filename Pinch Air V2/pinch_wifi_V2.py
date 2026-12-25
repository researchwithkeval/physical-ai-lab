import cv2, math, socket, time, serial
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# --- UPDATE THESE TWO ---
ESP_IP, ESP_PORT = "10.202.154.2", 4210  # Replace with your home NodeMCU IP
UNO_PORT = "COM7"                         # Replace with your Uno's COM port

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
uno = serial.Serial(UNO_PORT, 115200, timeout=0.05)
time.sleep(2)  # Wait for Uno to finish auto-reset on serial connect

opts = vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path="hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
)

cap = cv2.VideoCapture(0)
led_state, speed_state, last_ack = None, None, "-"
t0, last_ts = time.monotonic(), -1

with vision.HandLandmarker.create_from_options(opts) as detector:
    while cap.isOpened():
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        ts = max(last_ts + 1, int((time.monotonic() - t0) * 1000))
        last_ts = ts

        res = detector.detect_for_video(
            mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts
        )

        new_led = "OFF"
        new_speed = None

        if res.hand_landmarks:
            lm = res.hand_landmarks[0]
            # 1) Pinch -> NodeMCU V3 (Wi-Fi UDP)
            if math.hypot(lm[4].x - lm[8].x, lm[4].y - lm[8].y) < 0.05:
                new_led = "ON"

            # 2) Hand X-position (landmark 9 = middle knuckle) -> Uno (USB Serial)
            x = lm[9].x
            if x < 0.33:
                new_speed = "SLOW"
            elif x < 0.66:
                new_speed = "MED"
            else:
                new_speed = "FAST"

        if new_led != led_state:
            sock.sendto(new_led.encode(), (ESP_IP, ESP_PORT))
            led_state = new_led

        if new_speed and new_speed != speed_state:
            uno.write((new_speed + "\n").encode())
            speed_state = new_speed

        # Read any ACK returned by Uno
        if uno.in_waiting:
            last_ack = uno.readline().decode(errors="ignore").strip()

        cv2.putText(frame, f"UDP LED: {led_state} | UNO: {speed_state} | {last_ack}",
                    (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Dual-Board Control (UDP + Serial)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
uno.close()
cv2.destroyAllWindows()