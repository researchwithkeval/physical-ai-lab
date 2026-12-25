const int LED_PIN = LED_BUILTIN;
unsigned long lastBlink = 0;
unsigned long interval = 500; // default blink speed (ms)
bool ledState = LOW;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd == "FAST")      { interval = 100; Serial.println("ACK:FAST"); }
    else if (cmd == "MED")  { interval = 350; Serial.println("ACK:MED"); }
    else if (cmd == "SLOW") { interval = 900; Serial.println("ACK:SLOW"); }
  }

  unsigned long now = millis();
  if (now - lastBlink >= interval) {
    lastBlink = now;
    ledState = !ledState;
    digitalWrite(LED_PIN, ledState);
  }
}
