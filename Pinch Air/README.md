# Pinch Air

**Pinch Air** is a real-time **Computer Vision → Wi-Fi UDP → Hardware** controller. Pinching your thumb and index finger in front of a webcam wirelessly toggles the onboard LED of a NodeMCU V3 (`ESP8266`) over local Wi-Fi.

![Pinch Air Mind Map](./Mind_Map.png)

## How It Works

```text
[Laptop Webcam]
      │
      ▼
[OpenCV + MediaPipe HandLandmarker]
  (tracks thumb tip lm[4] & index tip lm[8])
      │
      ▼
[Pinch Detection]
  (distance < 0.05 -> "ON", else "OFF"; sent only on state change)
      │
      ▼  Wi-Fi UDP (Port 4210)
[NodeMCU V3 / ESP8266]
  (active-LOW onboard LED on LED_BUILTIN / GPIO2)
```

1. **Video Capture & Preprocessing (`pinch_wifi.py`):** OpenCV reads frames from the default webcam (`cv2.VideoCapture(0)`), mirrors them horizontally for natural interaction, and converts `BGR` frames to `RGB`.
2. **Hand Landmark Detection:** MediaPipe's `HandLandmarker` runs in `VIDEO` mode using monotonically increasing millisecond timestamps and returns 21 normalized 3D hand landmarks per frame (tracking 1 hand).
3. **Pinch Logic & Change-Only UDP:** The script calculates the Euclidean distance between the thumb tip (`lm[4]`) and index fingertip (`lm[8]`) using `math.hypot`. If the distance is less than `0.05`, the state is `"ON"`, otherwise `"OFF"`. A UDP packet is sent to the NodeMCU on port `4210` only when the state changes (`new_state != state`), avoiding unnecessary network traffic.
4. **Hardware Control (`ESP8266_WIFI_Connect.ino`):** The NodeMCU connects to Wi-Fi, prints its local IP address at `115200` baud, and listens for UDP packets on port `4210`. Receiving `"ON"` drives `LED_BUILTIN` `LOW` (LED on), and receiving `"OFF"` drives it `HIGH` (LED off).

## Project Structure

```text
Pinch Air/
├── ESP8266_WIFI_Connect/
│   └── ESP8266_WIFI_Connect.ino   # NodeMCU V3 (ESP8266) UDP listener firmware
├── Mind_Map.png                   # Project overview mind map
├── pinch_wifi.py                  # Webcam hand-tracking & UDP sender script
└── README.md                      # Project documentation
```

*(The `hand_landmarker.task` model file is downloaded locally and excluded from Git.)*

## Hardware & Software Requirements

* **Hardware:** NodeMCU V3 (`ESP8266`, ESP-12E module), USB data cable, and a webcam
* **Host OS:** Windows
* **Python Packages:** `mediapipe` (`mediapipe.tasks` API), `opencv-python`, `pyserial`, `scikit-learn`
* **Model Asset:** `hand_landmarker.task` (float16)
* **Firmware Tooling:** Arduino IDE with the `esp8266` board package (**NodeMCU 1.0 (ESP-12E Module)**)

## Setup & Usage

### 1. Python Setup

Run from inside the `Pinch Air` folder:

```powershell
pip install mediapipe opencv-python pyserial scikit-learn
curl.exe -L -o hand_landmarker.task "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
```

### 2. Flash the NodeMCU V3

1. In Arduino IDE, add the ESP8266 Boards Manager URL:
   `https://arduino.esp8266.com/stable/package_esp8266com_index.json`
2. Select **Tools → Board → esp8266 → NodeMCU 1.0 (ESP-12E Module)**.
3. Open `ESP8266_WIFI_Connect/ESP8266_WIFI_Connect.ino` and replace `YOUR_WIFI_SSID` and `YOUR_WIFI_PASSWORD` with your Wi-Fi credentials (or Windows Mobile Hotspot if your router blocks local device-to-device traffic).
4. Upload the sketch, open **Serial Monitor** at `115200` baud, and copy the printed IP address (for example, `192.168.1.106`).

> **Note:** The NodeMCU V3 onboard blue LED is **active-LOW** (`LOW` = ON, `HIGH` = OFF).

### 3. Run the Vision Controller

1. Set `ESP_IP` in `pinch_wifi.py` to your NodeMCU's IP address and keep `ESP_PORT = 4210`.
2. From inside the `Pinch Air` folder, run:
   ```powershell
   python pinch_wifi.py
   ```
3. Pinch your thumb and index finger in front of the webcam to turn the LED **ON**, and open your fingers to turn it **OFF**. Press **`q`** to quit.

## Configuration

| Parameter | File | Default | Description |
| --- | --- | --- | --- |
| `ESP_IP` | `pinch_wifi.py` | `"192.168.1.106"` | Local IP address of the NodeMCU V3 |
| `ESP_PORT` | `pinch_wifi.py` / `.ino` | `4210` | UDP port used for command packets |
| Pinch threshold | `pinch_wifi.py` | `0.05` | Normalized distance between `lm[4]` and `lm[8]` |
| `num_hands` | `pinch_wifi.py` | `1` | Maximum number of hands tracked |

## Troubleshooting

* **Garbled Serial output on boot:** Expected behavior — ESP8266 prints boot logs at `74880` baud before switching to `115200`.
* **`LED: ON` on screen but hardware does not react:** Make sure both devices are on the same Wi-Fi network. If your router enables AP isolation, connect both laptop and NodeMCU to a Windows Mobile Hotspot.
* **Upload stuck on `Connecting...`:** Hold the **FLASH** button, tap **RST**, and release **FLASH** once uploading starts.
* **Model file not found:** Confirm `hand_landmarker.task` is inside the `Pinch Air` folder and run `pinch_wifi.py` from that directory.
