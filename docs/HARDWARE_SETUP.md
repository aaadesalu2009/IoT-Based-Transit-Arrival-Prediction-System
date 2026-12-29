# ESP32 Hardware Setup Guide 🛠️

This guide will help you connect your ESP32 GPS tracker to the SafeRide system.

## 1. Hardware Requirements
*   ESP32 Development Board (e.g., ESP32 DevKit V1)
*   GPS Module (NEO-6M or similar)
*   Jumper Wires

## 2. Wiring Diagram 🔌
Connect the GPS module to the ESP32 as follows:

| GPS Module | ESP32 Pin | Logic |
| :--- | :--- | :--- |
| **VCC** | **3.3V** or **5V** | Power |
| **GND** | **GND** | Ground |
| **RX** | **GPIO 17** | ESP32 transmits to GPS |
| **TX** | **GPIO 16** | GPS transmits to ESP32 |

> **Note:** We use `Serial1` on pins 16 (RX) and 17 (TX) in the code.

## 3. Software Setup (Arduino IDE) 💻

1.  **Download Arduino IDE**: [Install here](https://www.arduino.cc/en/software)
2.  **Install ESP32 Board Manager**:
    *   Go to **File > Preferences**.
    *   Add this URL to "Additional Boards Manager URLs": `https://dl.espressif.com/dl/package_esp32_index.json`
    *   Go to **Tools > Board > Boards Manager**, search for "esp32", and install **esp32 by Espressif Systems**.
3.  **Install GPS Library**:
    *   Go to **Sketch > Include Library > Manage Libraries**.
    *   Search for **TinyGPSPlus**.
    *   Click **Install** (by Mikal Hart).

## 4. Configuration ⚙️

1.  Open the file `esp32/bus_tracker.ino` in Arduino IDE.
2.  **WiFi Settings**:
    *   Update `WIFI_SSID` with your WiFi name.
    *   Update `WIFI_PASSWORD` with your WiFi password.
3.  **Server Connection**:
    *   Find your computer's IP address:
        *   **Windows**: Open Command Prompt, type `ipconfig`, look for "IPv4 Address" (e.g., `192.168.0.105`).
    *   Update `SERVER_URL` in the code:
        *   Change `<YOUR_LAPTOP_IP>` to the address you found.
        *   Example: `const char* SERVER_URL = "http://192.168.0.105:5000/api/gps-data";`

## 5. Flash the Code ⚡

1.  Connect your ESP32 to your computer via USB.
2.  Select your board in Arduino IDE: **Tools > Board > DOIT ESP32 DEVKIT V1** (or similar).
3.  Select the Port: **Tools > Port > COM...**
4.  Click the **Arrow (Upload)** button.
    *   *Tip: If it fails to connect, try holding the "BOOT" button on the ESP32 when you see "Connecting..."*

## 6. Verify It Works ✅

1.  Open the **Serial Monitor** (magnifying glass icon top-right) and set baud rate to **115200**.
2.  You should see:
    *   `Wifi Connected!`
    *   `IP: ...`
3.  Wait for the GPS to get a fix (the LED on the GPS module should start blinking).
4.  Once valid data is found, you will see `Uploading: {...}`.
5.  Check your **SafeRide Dashboard**—the bus should appear!
