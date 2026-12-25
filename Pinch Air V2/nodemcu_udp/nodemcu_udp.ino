#include <ESP8266WiFi.h>
#include <WiFiUdp.h>

const char* SSID = "YOUR_WIFI";
const char* PASS = "YOUR_PASS";
WiFiUDP udp;
char buf[32];

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, HIGH); // OFF (NodeMCU blue LED is active-LOW)
  WiFi.begin(SSID, PASS);
  while (WiFi.status() != WL_CONNECTED) delay(300);
  Serial.println();
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
  udp.begin(4210);
}

void loop() {
  int n = udp.parsePacket();
  if (n > 0) {
    int len = udp.read(buf, sizeof(buf) - 1);
    buf[len] = '\0';
    String cmd = String(buf);
    cmd.trim();
    if (cmd == "ON")  digitalWrite(LED_BUILTIN, LOW);  // ON
    if (cmd == "OFF") digitalWrite(LED_BUILTIN, HIGH); // OFF
  }
}
