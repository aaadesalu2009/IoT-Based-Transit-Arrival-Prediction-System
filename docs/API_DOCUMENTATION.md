# API Documentation

## Authentication
- **ESP32**: Requires `X-API-Key` header with value matching `ESP32_API_KEY` in `.env`.
- **Dashboard**: Login endpoint returns a JWT token. This token should be included in future requests (Header: `Authorization: <token>`).

## Endpoints

### GPS Data (ESP32)
- **POST** `/api/gps-data`
  - Headers: `X-API-Key: <key>`, `Content-Type: application/json`
  - Body:
    ```json
    {
      "device_id": "BUS_001",
      "latitude": 6.5244,
      "longitude": 3.3792,
      "speed": 45.0,
      "satellites": 8
    }
    ```

### Dashboard
- **POST** `/api/dashboard/login`
  - Body: `{"username": "admin", "password": "..."}`
  - Returns: `{"token": "..."}`

- **GET** `/api/buses/active`
  - Returns list of active buses with current location.

### WhatsApp (Twilio Webhook)
- **POST** `/api/whatsapp/webhook`
  - Handles incoming messages from Twilio.
