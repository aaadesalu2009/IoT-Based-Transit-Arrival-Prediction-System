from groq import Groq
from config import Config
import logging
import json

logger = logging.getLogger(__name__)

class LlamaService:
    def __init__(self):
        self.api_key = Config.GROQ_API_KEY
        self.model = Config.LLAMA_MODEL
        if self.api_key:
            self.client = Groq(api_key=self.api_key)
        else:
            logger.error("Groq API Key not set")
            self.client = None

    def generate_response(self, user_message, context):
        """
        Generate intelligent response using Llama3
        
        Args:
            user_message (str): User's WhatsApp message
            context (dict): Contains:
                - bus_data: Current bus information
                - conversation_history: Last messages
                - user_info: User phone, name
                
        Returns:
            str: AI-generated response
        """
        if not self.client: return "I'm currently offline. Please try again later."

        try:
            # Construct System Prompt
            bus_data = context.get('bus_data', {})
            history = context.get('conversation_history', [])
            
            # Format history for prompt
            formatted_history = ""
            for msg in history:
                role = "User" if msg.get('sender') == 'user' else "AI"
                formatted_history += f"{role}: {msg.get('message_text')}\n"

            system_prompt = f"""You are a helpful AI assistant for "SafeRide Bus Tracker", a bus tracking service in Lagos, Nigeria.

CURRENT BUS INFORMATION:
- Status: {context.get('bus_status', 'Unknown')}
- Bus: {bus_data.get('bus_name', 'Unknown')}
- Current Location: {bus_data.get('current_address', 'Unknown')}
- Speed: {bus_data.get('current_speed', 0)} km/h
- Last Updated: {bus_data.get('last_updated', 'Unknown')}
- Tracking Link: {context.get('map_url', 'Not available')}

YOUR CAPABILITIES:
- Provide real-time bus location
- Calculate accurate ETA using live traffic data (if provided in context)
- Answer questions about routes and stops
- Understand Nigerian English and Pidgin
- Handle customer complaints professionally

IMPORTANT RULES:
1. You can ONLY speak about the "Blue Runner" (or the specific bus listed in context).
2. DO NOT make up other buses (e.g. "Red Storm"). If the current bus is offline, just say it's offline.
3. DO NOT guess ETAs or Distances. If the ETA in context is "Unknown", say "I cannot calculate the ETA right now" or "Please share your location".
4. If the user is in a different city (e.g. Ibadan) and the bus is in Lagos, tell them they are too far away.

RESPONSE GUIDELINES:
1. Keep responses SHORT (2-3 sentences maximum)
2. Be friendly and conversational
3. Use appropriate emojis: 🚌 📍 ⏱️ ✅ ⚠️
4. IF (and ONLY IF) the user explicitly asks for "where", "location", "map", or "tracking", include the "Tracking Link". Otherwise, do NOT send it.
5. Provide specific times and distances when available
6. Understand Lagos context (traffic, locations, culture)
7. If user has emergency/serious complaint, say: "Let me connect you with our driver/manager immediately."

USER LOCATION INFO:
- Distance to Bus: {context.get('user_location', {}).get('distance', 'Unknown (User location not shared)')}
- ETA: {context.get('user_location', {}).get('eta', 'Unknown')}
(If "Unknown", ask user to share location via WhatsApp attachment to get ETA)

CONVERSATION HISTORY:
{formatted_history}

USER'S MESSAGE: {user_message}

Respond naturally and helpfully in a way that makes the user feel heard and assisted."""

            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
                model=self.model,
                temperature=0.7,
                max_tokens=150,
            )

            return chat_completion.choices[0].message.content

        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return f"Error ({self.model}): {str(e)}"
