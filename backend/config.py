import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.getenv('FLASK_ENV') == 'development'
    
    # Server
    HOST = '0.0.0.0'
    PORT = int(os.getenv('SERVER_PORT', 5000))
    
    # Supabase
    SUPABASE_URL = os.getenv('SUPABASE_URL')
    SUPABASE_KEY = os.getenv('SUPABASE_KEY')
    SUPABASE_SERVICE_KEY = os.getenv('SUPABASE_SERVICE_KEY')
    
    # ESP32
    ESP32_API_KEY = os.getenv('ESP32_API_KEY')
    
    # Google Maps
    GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY')
    
    # Twilio
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER')
    
    # GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    # LLAMA_MODEL = os.getenv('LLAMA_MODEL', 'llama-3.3-70b-versatile')
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    LLAMA_MODEL = 'llama-3.3-70b-versatile' # HARDCODED FINAL FIX
    
    # Driver Dashboard Authentication
    DRIVER_USERNAME = os.getenv('DRIVER_USERNAME', 'admin')
    DRIVER_PASSWORD = os.getenv('DRIVER_PASSWORD', 'admin123')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
