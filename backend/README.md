# Bus Tracking System - Backend

## Prerequisites
- Python 3.9+
- Supabase Account
- Twilio Account
- Google Maps API Key
- Groq Cloud API Key

## Setup
1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your API keys.
   ```bash
   cp .env.example .env
   ```

## Running the Server
```bash
python app.py
```
The server will start on port 5000 (default).

## Database Setup
Run the SQL scripts provided in `docs/` or the prompt in your Supabase SQL Editor to create the necessary tables.
