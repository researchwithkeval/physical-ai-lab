# Physical AI Lab — Pinch to Wi-Fi Hardware

A real-time **Computer Vision → Wi-Fi UDP → Hardware** closed-loop prototype built as **Win #1** of the Physical AI Sprint. Pinching your thumb and index finger in front of a laptop webcam wirelessly toggles the onboard LED of a NodeMCU V3 (ESP8266) over local Wi-Fi.

## Architecture

```
[Laptop Webcam]
      │
      ▼
[OpenCV + MediaPipe HandLandmarker]  (tracks thumb tip lm[4] & index tip lm[8])
      │
      ▼
[Pinch Logic]  (math.hypot distance < 0.05 -> "ON" else "OFF", sent only on change)
      │
      ▼  Wi-Fi UDP (Port 4210)
[NodeMCU V3 / ESP8266]  (active-LOW onboard LED on GPIO2 / LED_BUILTIN)
```

## Hardware & Software Stack

* **Hardware:** NodeMCU V3 (`ESP8266`, ESP-12E module) + USB data cable
* **Host OS:** Windows
* **Python Libraries:** `mediapipe` (`mediapipe.tasks` API), `opencv-python`, `pyserial`, `scikit-learn`
* **Model Asset:** `hand_landmarker.task` (float16)
* **Firmware:** Arduino IDE (`esp8266` board package, selected as **NodeMCU 1.0 (ESP-12E Module)**)

## Quick Start

### 1. Python Setup

```powershell
pip install mediapipe opencv-python pyserial scikit-learn
curl.exe -L -o hand_landmarker.task "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
```

### 2. Flash NodeMCU V3

1. In Arduino IDE, add the ESP8266 Boards Manager URL:
   `https://arduino.esp8266.com/stable/package_esp8266com_index.json`
2. Select **Tools → Board → esp8266 → NodeMCU 1.0 (ESP-12E Module)**.
3. Update `SSID` and `PASS` in the NodeMCU UDP sketch with your Wi-Fi credentials (or Windows Mobile Hotspot if your router blocks local device-to-device traffic).
4. Upload the sketch, open **Serial Monitor** at `115200` baud, and copy the printed IP address (e.g., `192.168.1.106`).

> **Note:** The NodeMCU V3 onboard blue LED is **active-LOW** (`LOW` = ON, `HIGH` = OFF).

### 3. Run the Vision Controller

1. Set `ESP_IP` in `pinch_wifi.py` to your NodeMCU's IP address and keep `ESP_PORT = 4210`.
2. Run:
   ```powershell
   python pinch_wifi.py
   ```
3. Pinch your thumb and index finger in front of the webcam to turn the LED **ON**. Open your fingers to turn it **OFF**. Press `q` to quit.

## What I Learned / Key Concepts

* **MediaPipe Tasks API (`RunningMode.VIDEO`):** Requires strictly increasing millisecond timestamps and tracks 21 normalized 3D hand landmarks.
* **Change-Only Messaging:** Sending UDP packets only when the state flips (`new_state != state`) prevents flooding the local network.
* **UDP vs. TCP:** UDP offers low-latency fire-and-forget packets ideal for fast real-time hardware commands.
* **Active-LOW Logic:** On ESP8266 NodeMCU boards, `digitalWrite(LED_BUILTIN, LOW)` illuminates the onboard LED.

## Troubleshooting

* **Garbled Serial output on boot:** Normal—ESP8266 prints boot logs at `74880` baud before switching to `115200`.
* **`LED: ON` on screen but hardware doesn't react:** Your Wi-Fi router may isolate clients (AP isolation). Connect both laptop and NodeMCU to a Windows Mobile Hotspot.
* **Upload stuck on `Connecting...`:** Hold the **FLASH** button, tap **RST**, and release **FLASH** once writing begins.

## Next Milestones (Physical AI Sprint)

- [x] **Win #1:** Webcam pinch → Wi-Fi UDP → NodeMCU V3 onboard LED
- [ ] **Boss Fight 1:** Dual-board protocol rig (NodeMCU over UDP + Arduino Uno over USB Serial with non-blocking `millis()`)
- [ ] **Boss Fight 2:** "Camera Teaches Wi-Fi" — auto-label `EMPTY` vs `PERSON` using webcam while logging NodeMCU RSSI into CSV and training a `scikit-learn` classifier
- [ ] **Fault-Safety Upgrade:** JSON command schema, 2-second watchdog safe state, and basic `pytest` edge-case checks
- [ ] **Home Upgrade:** Swap in ESP32 for true **Wi-Fi CSI** sensing and drive physical actuators (servos / robotic hand / PID bot) via MQTT / UART / I2C