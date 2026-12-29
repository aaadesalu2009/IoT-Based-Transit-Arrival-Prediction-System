/**
 * SafeRide Bus Tracker - ESP32 Firmware
 *
 * Hardware Requirements (see docs/HARDWARE_SETUP.md):
 * - ESP32 Development Board (e.g., ESP32 DevKit V1)
 * - GPS Module (NEO-6M or similar)
 *
 * Wiring:
 * - GPS VCC -> ESP32 3.3V (or 5V)
 * - GPS GND -> ESP32 GND
 * - GPS RX  -> ESP32 GPIO 17 (ESP32 transmits to GPS)
 * - GPS TX  -> ESP32 GPIO 16 (GPS transmits to ESP32)
 *
 * Libraries (Arduino IDE Library Manager):
 * - TinyGPSPlus (by Mikal Hart)
 * - ArduinoJson (by Benoit Blanchon)
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <TinyGPSPlus.h>
#include <ArduinoJson.h>

// --- Configuration ---
// Set your WiFi name and password.
const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// Set your laptop/server IP and the API key.
// The API key must match ESP32_API_KEY in backend/.env.
const char* SERVER_URL = "http://<YOUR_LAPTOP_IP>:5000/api/gps-data";
const char* DEVICE_ID = "BUS_001";
const char* API_KEY = "YOUR_ESP32_API_KEY";

// GPS module connection on Serial1 (GPIO 16 = RX, GPIO 17 = TX)
static const int GPS_RX_PIN = 16;
static const int GPS_TX_PIN = 17;
static const uint32_t GPS_BAUD = 9600;

// Send a location update every 5 seconds.
const unsigned long UPLOAD_INTERVAL_MS = 5000;
unsigned long lastUploadTime = 0;

TinyGPSPlus gps;

void setup() {
  Serial.begin(115200);

  // Start the GPS module.
  Serial1.begin(GPS_BAUD, SERIAL_8N1, GPS_RX_PIN, GPS_TX_PIN);
  Serial.println("GPS tracker starting...");

  setupWiFi();
  Serial.println("Waiting for a GPS fix...");
}

void loop() {
  // Read GPS data continuously.
  while (Serial1.available() > 0) {
    gps.encode(Serial1.read());
  }

  if (millis() - lastUploadTime >= UPLOAD_INTERVAL_MS) {
    lastUploadTime = millis();

    if (!gps.location.isValid()) {
      Serial.println("No GPS fix yet. Skipping upload.");
      return;
    }

    if (WiFi.status() != WL_CONNECTED) {
      Serial.println("WiFi disconnected. Reconnecting...");
      WiFi.reconnect();
      return;
    }

    uploadLocation();
  }
}

void setupWiFi() {
  Serial.print("Connecting to WiFi");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.println("Wifi Connected!");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
}

void uploadLocation() {
  // Build the JSON payload expected by POST /api/gps-data.
  StaticJsonDocument<256> doc;
  doc["device_id"] = DEVICE_ID;
  doc["latitude"] = gps.location.lat();
  doc["longitude"] = gps.location.lng();
  doc["speed"] = gps.speed.isValid() ? gps.speed.kmph() : 0.0;
  doc["satellites"] = gps.satellites.isValid() ? gps.satellites.value() : 0;
  doc["altitude"] = gps.altitude.isValid() ? gps.altitude.meters() : 0.0;

  String requestBody;
  serializeJson(doc, requestBody);
  Serial.print("Uploading: ");
  Serial.println(requestBody);

  HTTPClient http;
  http.begin(SERVER_URL);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-API-Key", API_KEY);
  http.setTimeout(5000);

  int httpCode = http.POST(requestBody);

  if (httpCode > 0) {
    Serial.print("Server response: ");
    Serial.println(http.getString());
  } else {
    Serial.print("Upload failed. Error: ");
    Serial.println(http.errorToString(httpCode));
  }

  http.end();
}
