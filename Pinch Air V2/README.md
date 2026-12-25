# Pinch Air V2

**Pinch Air V2** is a real-time **Dual-Board Hand Gesture Controller** powered by OpenCV and MediaPipe. A single webcam stream controls two microcontrollers simultaneously over different protocols:

- **NodeMCU V3 (`ESP8266`)** over **Wi-Fi UDP** — pinch gesture toggles the onboard blue LED `ON`/`OFF`.
- **Arduino Uno** over **USB Serial** — horizontal hand position controls the onboard LED blink speed (`SLOW` / `MED` / `FAST`) with `ACK` confirmation back to the laptop.

## Gesture Controls

| Gesture | Target Board & Protocol | Expected Result |
| --- | --- | --- |
| **Pinch** (thumb tip `lm[4]` + index tip `lm[8]`) | NodeMCU V3 (**Wi-Fi UDP**, port `4210`) | Blue LED turns **ON** when pinched, **OFF** when open (`UDP LED: ON/OFF` on screen) |
| **Move Hand Left / Center / Right** (middle knuckle `lm[9]`) | Arduino Uno (**USB Serial**, `115200` baud) | Left = `SLOW` (900 ms) · Center = `MED` (350 ms) · Right = `FAST` (100 ms) (`ACK:SLOW/MED/FAST` on screen) |

Both gestures can be used one at a time or together.

## How It Works

```text
                       [Laptop Webcam]
                              │
                              ▼
             [OpenCV + MediaPipe HandLandmarker]
             (lm[4] thumb tip, lm[8] index tip, lm[9] middle knuckle)
                    ┌─────────┴─────────┐
                    ▼                   ▼
          [Pinch Detection]     [X-Position Zones]
       dist(4, 8) < 0.05 ->     x < 0.33  -> SLOW
           "ON" / "OFF"         x < 0.66  -> MED
       (sent only on change)    else      -> FAST
                    │           (sent only on change)
                    ▼                   ▼
        Wi-Fi UDP (Port 4210)   USB Serial (115200 baud)
                    │                   │  ▲ ACK:<SPEED>
                    ▼                   ▼  │
           [NodeMCU V3 / ESP8266]   [Arduino Uno]
          (active-LOW LED_BUILTIN)  (non-blocking millis() blink)
```

1. **Vision & Tracking (`pinch_wifi_V2.py`):** OpenCV captures and mirrors webcam frames (`cv2.VideoCapture(0)`), converts `BGR` to `RGB`, and passes them to MediaPipe `HandLandmarker` in `VIDEO` mode with strictly increasing millisecond timestamps.
2. **Pinch → Wi-Fi UDP (`nodemcu_udp.ino`):** Computes Euclidean distance between `lm[4]` and `lm[8]` via `math.hypot`. Sends `"ON"` when distance `< 0.05`, otherwise `"OFF"`, only when the state flips (`new_led != led_state`). The ESP8266 listens on UDP port `4210` and drives its **active-LOW** onboard LED (`LOW` = ON, `HIGH` = OFF).
3. **Hand X-Position → USB Serial (`uno_serial.ino`):** Reads `lm[9].x` (normalized `0.0`–`1.0`) and maps it into three zones (`SLOW`, `MED`, `FAST`). Sends newline-terminated commands only on zone change (`new_speed != speed_state`). The Arduino Uno adjusts its non-blocking `millis()` blink interval and replies with `ACK:SLOW`, `ACK:MED`, or `ACK:FAST`, which the laptop displays on the video overlay.

## Project Structure

```text
Pinch Air V2/
├── nodemcu_udp/
│   └── nodemcu_udp.ino      # NodeMCU V3 (ESP8266) Wi-Fi UDP listener firmware
├── uno_serial/
│   └── uno_serial.ino       # Arduino Uno non-blocking USB Serial blink firmware
├── pinch_wifi_V2.py         # Dual-board webcam hand-tracking controller
└── README.md                # Project documentation
```

*(The `hand_landmarker.task` model file is downloaded locally and excluded from Git.)*

## Hardware & Software Requirements

* **Hardware:**
  * NodeMCU V3 (`ESP8266`, ESP-12E module) + USB data cable
  * Arduino Uno + USB cable
  * Laptop/PC with webcam
* **Host OS:** Windows
* **Python Packages:** `mediapipe` (`mediapipe.tasks` API), `opencv-python`, `pyserial`
* **Model Asset:** `hand_landmarker.task` (float16)
* **Firmware Tooling:** Arduino IDE (with `esp8266` board package for NodeMCU 1.0 + standard Arduino AVR board for Uno)

## Setup & Usage

### 1. Python Setup

Run from inside the `Pinch Air V2` folder:

```powershell
pip install mediapipe opencv-python pyserial
curl.exe -L -o hand_landmarker.task "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
```

### 2. Flash the NodeMCU V3

1. Open `nodemcu_udp/nodemcu_udp.ino` in Arduino IDE.
2. Select **Tools → Board → esp8266 → NodeMCU 1.0 (ESP-12E Module)**.
3. Replace `YOUR_WIFI` and `YOUR_PASS` with your Wi-Fi credentials.
4. Upload the sketch, open **Serial Monitor** at `115200` baud, copy the printed `IP: 192.168.x.x` address, then close Serial Monitor.

> **Note:** The NodeMCU V3 onboard blue LED is **active-LOW** (`LOW` = ON, `HIGH` = OFF).

### 3. Flash the Arduino Uno

1. Open `uno_serial/uno_serial.ino` in Arduino IDE.
2. Select **Tools → Board → Arduino AVR Boards → Arduino Uno** and choose the Uno's COM port.
3. Upload the sketch, then **close Serial Monitor** so Python can open the COM port.

### 4. Run the Dual-Board Controller

1. Update these two lines at the top of `pinch_wifi_V2.py`:
   - `ESP_IP` → your NodeMCU's printed IP address
   - `UNO_PORT` → your Arduino Uno's COM port (e.g., `"COM7"`)
2. From inside the `Pinch Air V2` folder, run:
   ```powershell
   python pinch_wifi_V2.py
   ```
3. Perform the pinch and left/center/right gestures in front of the webcam. Press **`q`** to quit.

## Configuration

| Parameter | File | Current Value | Description |
| --- | --- | --- | --- |
| `ESP_IP` | `pinch_wifi_V2.py` | `"10.202.154.2"` | Local IP address of the NodeMCU V3 |
| `ESP_PORT` | `pinch_wifi_V2.py` / `nodemcu_udp.ino` | `4210` | UDP port for NodeMCU commands |
| `UNO_PORT` | `pinch_wifi_V2.py` | `"COM7"` | Serial COM port of the Arduino Uno |
| Baud rate | `pinch_wifi_V2.py` / `uno_serial.ino` | `115200` | USB Serial baud rate |
| Pinch threshold | `pinch_wifi_V2.py` | `0.05` | Normalized distance between `lm[4]` and `lm[8]` |
| `SLOW` / `MED` / `FAST` | `uno_serial.ino` | `900` / `350` / `100` ms | Non-blocking LED blink intervals |

## Troubleshooting

* **PermissionError / Access denied on `UNO_PORT`:** Close Arduino IDE's Serial Monitor (only one app can hold a COM port at a time).
* **`UDP LED: ON` on screen but NodeMCU LED does not react:** Verify `ESP_IP` matches the NodeMCU's Serial Monitor output and both devices are on the same Wi-Fi network (use a Windows Mobile Hotspot if your router enables AP isolation).
* **No `ACK` shown from Uno:** Confirm `uno_serial.ino` is uploaded, the baud rate is `115200`, and `pinch_wifi_V2.py` waits the 2-second auto-reset delay after opening serial.
* **Model file not found:** Confirm `hand_landmarker.task` is inside the `Pinch Air V2` folder and run `pinch_wifi_V2.py` from that directory.
