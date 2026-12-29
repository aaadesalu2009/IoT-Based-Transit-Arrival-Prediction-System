from flask import Blueprint, request, jsonify
from extensions import socketio
from services.supabase_service import SupabaseService
from services.twilio_service import TwilioService
from services.llama_service import LlamaService
from services.websocket_service import WebSocketService
from config import Config
import logging

whatsapp_bp = Blueprint('whatsapp', __name__)
logger = logging.getLogger(__name__)

supabase = SupabaseService()
twilio = TwilioService()
llama = LlamaService()
ws = WebSocketService(socketio)

@whatsapp_bp.route('/webhook', methods=['POST'])
def whatsapp_webhook():
    try:
        incoming_msg = request.values.get('Body', '').strip()
        sender = request.values.get('From', '')
        
        if not sender:
            return "No sender", 400

        # Ensure phone format (remove whatsapp: prefix for DB storage if preferred, 
        # but Twilio uses it. Let's keep it consistent or store pure number.)
        # Supabase service might expect pure number? 
        # Let's keep raw sender for now to avoid confusion.
        
        user_phone = sender.replace("whatsapp:", "")
        
        # 1. Get/Create Conversation
        # Assuming default bus ID for now or logic to assign bus
        # For demo, let's say user is interesting in "BUS_001" or we find active conversation
        conversation = supabase.get_conversation_by_phone(user_phone)
        if not conversation:
            # Verify bus exists before linking? 
            # For now hardcode BUS_001
            conversation = supabase.create_conversation(user_phone, "User", "BUS_001") # Default bus
            if not conversation:
                 logger.error("Failed to create conversation")
                 return "Error creating conversation", 500
        
        conv_id = conversation['conversation_id']
        
        # 2. Handle Message Content (Text vs Location)
        lat = request.values.get('Latitude')
        lng = request.values.get('Longitude')
        
        user_location_context = {}
        
        if lat and lng:
            incoming_msg = f"Shared Location: {lat}, {lng}"
            # Calculate ETA immediately
            from services.google_maps_service import GoogleMapsService
            maps = GoogleMapsService()
            
            bus = supabase.get_bus_by_device_id(conversation.get('bus_device_id', 'BUS_001'))
            if bus and bus.get('current_latitude'):
                eta_data = maps.calculate_eta(
                    bus['current_latitude'], bus['current_longitude'],
                    float(lat), float(lng)
                )
                if eta_data:
                    user_location_context = {
                        'distance': eta_data['distance_text'],
                        'eta': eta_data['duration_in_traffic_text'] 
                    }
                else:
                    user_location_context = {
                        'distance': "Too far or Error",
                        'eta': "Cannot calculate (possibly too far)"
                    }
            else:
                 user_location_context = {
                        'distance': "Bus Location Unknown",
                        'eta': "Unknown"
                    }
        
        supabase.save_message(conv_id, 'user', incoming_msg)
        
        # 3. Broadcast to Dashboard
        ws.broadcast_new_message({
            'conversation_id': conv_id,
            'sender': 'user',
            'message_text': incoming_msg,
            'user_phone': user_phone,
            'timestamp': request.values.get('Date')
        })
    
        if conversation.get('ai_enabled', True):
            # AI Mode
            # Get context
            bus = supabase.get_bus_by_device_id(conversation.get('bus_device_id', 'BUS_001'))
            
            # Check for staleness (like in gps_routes)
            bus_status = "Active"
            from datetime import datetime, timedelta
            if bus and bus.get('last_updated'):
                try:
                    last_updated_str = bus.get('last_updated')
                    if last_updated_str.endswith('Z'):
                        last_updated_str = last_updated_str[:-1]
                    if '.' in last_updated_str:
                        main_part, frac = last_updated_str.split('.')
                        last_updated = datetime.fromisoformat(main_part)
                    else:
                        last_updated = datetime.fromisoformat(last_updated_str)
                    
                    if (datetime.utcnow() - last_updated) > timedelta(minutes=5):
                        bus_status = "Offline (Not broadcasting)"
                        bus['current_speed'] = 0 # Force 0 if offline
                except:
                    pass
            elif bus:
                 bus_status = "Offline (No Data)"

            # Get history (last 10 messages)
            all_msgs = supabase.get_messages_by_conversation(conv_id)
            history = all_msgs[:-1][-10:] if all_msgs else []
            
            # Generate Map Link
            map_url = "Location unavailable"
            if bus and bus.get('current_latitude') and bus.get('current_longitude'):
                lat = bus['current_latitude']
                lng = bus['current_longitude']
                map_url = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
            
            context = {
                'bus_data': bus,
                'bus_status': bus_status,
                'conversation_history': history,
                'map_url': map_url,
                'user_location': user_location_context
            }
            
            ai_response_text = llama.generate_response(incoming_msg, context)
            
            # Send AI Response
            twilio.send_text_message(sender, ai_response_text)
            
            # Save AI Message
            supabase.save_message(conv_id, 'ai', ai_response_text)
            
            # Broadcast AI reply
            ws.broadcast_new_message({
                 'conversation_id': conv_id,
                 'sender': 'ai',
                 'message_text': ai_response_text,
                 'user_phone': user_phone
            })
        else:
            # Driver Mode - Do nothing, wait for driver
            pass
    
        return 'OK', 200
    except Exception as e:
        logger.error(f"Error in webhook: {str(e)}", exc_info=True)
        # DEBUG: Send error to user
        try:
            twilio.send_text_message(sender, f"Debug Error: {str(e)}")
        except:
            pass
        return "Internal Error", 500

@whatsapp_bp.route('/send', methods=['POST'])
def send_message():
    # Helper for dashboard to send manual message
    # Auth check needed (skip for brevity or add basic check)
    data = request.json
    to_phone = data.get('to_phone')
    message = data.get('message')
    conversation_id = data.get('conversation_id')
    
    if not all([to_phone, message, conversation_id]):
         return jsonify({'error': 'Missing fields'}), 400
         
    success = twilio.send_text_message(to_phone, message)
    if success:
        supabase.save_message(conversation_id, 'driver', message)
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error', 'message': 'Failed to send'}), 500
