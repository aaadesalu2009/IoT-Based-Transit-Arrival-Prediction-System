from twilio.rest import Client
from config import Config
import logging

logger = logging.getLogger(__name__)

class TwilioService:
    def __init__(self):
        self.account_sid = Config.TWILIO_ACCOUNT_SID
        self.auth_token = Config.TWILIO_AUTH_TOKEN
        self.from_number = Config.TWILIO_WHATSAPP_NUMBER
        
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
        else:
            logger.error("Twilio credentials not set")
            self.client = None

    def send_text_message(self, to_phone, message_text):
        if not self.client: return False
        try:
            # Ensure "whatsapp:" prefix
            if not to_phone.startswith('whatsapp:'):
                to_phone = f'whatsapp:{to_phone}'
            
            message = self.client.messages.create(
                from_=self.from_number,
                body=message_text,
                to=to_phone
            )
            logger.info(f"Message sent to {to_phone}: {message.sid}")
            return True
        except Exception as e:
            logger.error(f"Error sending Twilio message: {e}")
            return False

    def send_location_pin(self, to_phone, latitude, longitude, name, address):
        if not self.client: return False
        try:
            if not to_phone.startswith('whatsapp:'):
                to_phone = f'whatsapp:{to_phone}'
                
            message = self.client.messages.create(
                from_=self.from_number,
                body=f"{name}\n{address}",
                persistent_action=[f"geo:{latitude},{longitude}"], # Twilio WhatsApp location format
                to=to_phone
            )
            return True
        except Exception as e:
            logger.error(f"Error sending location pin: {e}")
            return False

    def send_url_message(self, to_phone, text, url):
        # WhatsApp treats URLs in text as clickable usually
        return self.send_text_message(to_phone, f"{text}\n{url}")

    def send_bus_location_update(self, to_phone, bus_data):
        msg = f"""🚌 Bus Update: {bus_data.get('bus_name', 'Bus')}

📍 Current Location:
{bus_data.get('current_address', 'Unknown')}

⏱️ Speed: {bus_data.get('current_speed', 0)} km/h

Last updated: {bus_data.get('last_updated', 'Just now')}"""
        return self.send_text_message(to_phone, msg)

    def send_eta_notification(self, to_phone, bus_name, eta_minutes, distance_km, stop_name):
        msg = f"""⏱️ Bus Arriving Soon!

Your bus ({bus_name}) is {eta_minutes:.1f} minutes away from {stop_name}.

Distance: {distance_km:.1f} km

Track live: https://maps.google.com/?q={stop_name}""" 
        return self.send_text_message(to_phone, msg)
