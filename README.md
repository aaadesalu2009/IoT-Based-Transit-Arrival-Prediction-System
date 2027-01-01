# SafeRide - IoT Bus Arrival Prediction System

SafeRide tracks buses in real time. A GPS module on each bus sends its
location to a server. Riders ask questions on WhatsApp and get answers about
the bus location and arrival time, in natural language, from an AI model.
Drivers and admins see all buses and chats on a web dashboard.

## How it works

```
ESP32 + GPS ──HTTP POST /api/gps-data──> Flask API ──> Supabase database
(one per bus, every 5 s)                   │
                                           ├──> Google Maps: turn coordinates into an address
                                           ├──> Socket.IO: push live updates to the dashboard
                                           └──> Driver dashboard (browser, at /dashboard)

Rider on WhatsApp ──Twilio webhook──> /api/whatsapp/webhook
                                           ├──> Google Maps: ETA from bus to rider location
                                           ├──> Groq LLaMA: write the reply
                                           └──> Twilio: send the WhatsApp reply
```

## Features

- Live bus map and list of active buses (a bus is active if it sent data in
  the last 5 minutes).
- GPS history for each bus.
- WhatsApp chat with AI replies about location, speed, and ETA.
- Users can share their location in WhatsApp to get an ETA.
- Driver can turn AI off for one chat and reply by hand from the dashboard.

## Project structure

```
bus-tracking-system/
├── backend/
│   ├── app.py                 Flask app, Socket.IO, blueprints
│   ├── config.py              Reads settings from backend/.env
│   ├── seed_data.py           Adds 3 demo buses and demo GPS points
│   ├── requirements.txt
│   ├── routes/                gps_routes.py, whatsapp_routes.py, dashboard_routes.py
│   ├── services/              Supabase, Google Maps, Twilio, Groq LLaMA, WebSocket
│   ├── templates/             login.html, dashboard.html, index.html
│   ├── static/                CSS and JS for the dashboard
│   └── .env.example
├── database/schema.sql        Supabase tables
├── docs/                      HARDWARE_SETUP.md, API_DOCUMENTATION.md
└── esp32/bus_tracker/         ESP32 GPS tracker code
```

## Preview

![SafeRide driver dashboard](docs/dashboard.png)

The driver dashboard. It shows the chat list, the live map, and active buses.
The list is empty until a bus sends GPS data. The map warning goes away when
the Google Maps key has billing enabled.

## What you need

- Python 3.9 or newer
- A [Supabase](https://supabase.com) project (Postgres database)
- A [Google Maps](https://developers.google.com/maps) API key with Geocoding
  and Distance Matrix enabled
- A [Twilio](https://www.twilio.com) account with the WhatsApp sandbox
- A [Groq](https://console.groq.com) API key for LLaMA
- ESP32 board and a NEO-6M (or similar) GPS module

## 1. Database

1. Create a Supabase project.
2. Open **SQL Editor** and run the full `database/schema.sql` file.
   It creates 6 tables: `buses`, `gps_locations`, `bus_stops`,
   `whatsapp_conversations`, `chat_messages`, `user_subscriptions`.
3. The login code also uses a `dashboard_users` table. `schema.sql` does not
   create it. Add it once in **SQL Editor**:
   ```sql
   CREATE TABLE IF NOT EXISTS dashboard_users (
     id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
     username TEXT UNIQUE NOT NULL,
     password_hash TEXT NOT NULL,
     created_at TIMESTAMPTZ DEFAULT NOW()
   );
   ```
4. Copy the project URL and keys from **Project Settings > API**.

## 2. Backend setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
copy .env.example .env         # Windows: copy,  macOS/Linux: cp
```

Fill in `backend/.env`:

```
FLASK_ENV=development
SECRET_KEY=change-me
SERVER_PORT=5000
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key
ESP32_API_KEY=make-a-random-key
GOOGLE_MAPS_API_KEY=your-google-key
TWILIO_ACCOUNT_SID=ACxxxxxxxx
TWILIO_AUTH_TOKEN=your-token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
GROQ_API_KEY=your-groq-key
DRIVER_USERNAME=admin
DRIVER_PASSWORD=change-this
JWT_SECRET_KEY=make-a-random-secret
```

## 3. Add demo data

```bash
python seed_data.py
```

This adds `BUS_001` (Blue Runner, Route A), `BUS_002` (Red Express, Route B),
and `BUS_003` (Green Hopper, Route A), with a random Lagos location for each.
Run it once. Run it again and it reports that the buses already exist.

## 4. Start the server

```bash
python app.py
```

Pages:

| URL | Page |
| --- | --- |
| `http://localhost:5000/login` | Driver/admin login |
| `http://localhost:5000/dashboard` | Live bus map and WhatsApp chat |
| `http://localhost:5000/` | Landing page |
| `http://localhost:5000/health` | Health check |

Login uses `DRIVER_USERNAME` / `DRIVER_PASSWORD` from `.env` the first time.
After a password change, the server uses the `dashboard_users` row in Supabase.

## 5. ESP32 tracker

See `docs/HARDWARE_SETUP.md` for the full wiring and Arduino IDE guide.

Short version:

1. Wire the GPS module: GPS TX to GPIO 16, GPS RX to GPIO 17, VCC and GND.
2. Install the ESP32 board package and the `TinyGPSPlus` and `ArduinoJson`
   libraries in Arduino IDE.
3. Open `esp32/bus_tracker/bus_tracker.ino` and set:
   - `WIFI_SSID` and `WIFI_PASSWORD`
   - `SERVER_URL` to `http://<your-computer-ip>:5000/api/gps-data`
   - `DEVICE_ID` to match a bus in the `buses` table (for example `BUS_001`)
   - `API_KEY` to the same value as `ESP32_API_KEY` in `.env`
4. Upload the code. Open Serial Monitor at 115200 baud.
5. Wait for a GPS fix. The board sends one location every 5 seconds.

The phone and the computer must be on the same WiFi network.

## 6. WhatsApp (Twilio)

1. In the Twilio Console, open **Messaging > Try it out > Send a WhatsApp
   message** and join the sandbox.
2. Start a tunnel to port 5000, for example:
   ```bash
   ngrok http 5000
   ```
3. In the Twilio sandbox settings, set **When a message comes in** to:
   ```
   https://<your-ngrok-url>/api/whatsapp/webhook
   ```
   Method: `POST`.
4. Send a message such as "Where is the bus?" from your phone.

Notes:
- The webhook links every new phone number to `BUS_001`.
- The AI reply uses the bus location from Supabase and the last 10 messages.
- A bus with no update for more than 5 minutes is reported as offline.

## API endpoints

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| POST | `/api/gps-data` | `X-API-Key` | ESP32 sends a location |
| GET | `/api/buses/active` | none | Buses seen in the last 5 minutes |
| GET | `/api/bus/<device_id>/location` | none | Last known bus location |
| GET | `/api/bus/<device_id>/history?start=&end=` | none | GPS history (Unix timestamps) |
| GET | `/api/bus/<device_id>/eta?stop_id=` | none | Placeholder; ETA is not ready |
| POST | `/api/whatsapp/webhook` | Twilio | Incoming WhatsApp message |
| POST | `/api/whatsapp/send` | none | Send a WhatsApp message |
| POST | `/api/dashboard/login` | none | Get a JWT token |
| GET | `/api/dashboard/conversations` | none | List chats |
| GET | `/api/dashboard/conversation/<id>/messages` | none | Chat messages |
| POST | `/api/dashboard/whatsapp/send` | none | Driver sends a reply |

See `docs/API_DOCUMENTATION.md` for request bodies.

## Known limits

- The Google Maps route (`routes/maps_routes.py`) is not written. The map
  blueprint is commented out in `app.py`.
- `/api/bus/<device_id>/eta` does not calculate an ETA. Stop data is not
  seeded, and `seed_stops()` is empty.
- Proximity alerts for subscribed users are not written yet. The
  `user_subscriptions` table exists but no code uses it.
- Dashboard endpoints do not check the JWT token yet.

## Security notes

- Do not commit `backend/.env`. It is in `.gitignore`.
- Change `DRIVER_PASSWORD`, `JWT_SECRET_KEY` and `ESP32_API_KEY` from the
  example values.
- The ESP32 URL must be reachable from the board. Do not use `localhost`.
