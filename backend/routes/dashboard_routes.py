from flask import Blueprint, request, jsonify
from extensions import socketio
from services.supabase_service import SupabaseService
from services.websocket_service import WebSocketService
from config import Config
import jwt
import datetime

dashboard_bp = Blueprint('dashboard', __name__)
supabase = SupabaseService()
ws = WebSocketService(socketio)

def token_required(f):
    # Basic decorator
    # In real app define wrapper
    return f 

from werkzeug.security import generate_password_hash, check_password_hash

@dashboard_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Missing credentials'}), 401

    username = data['username']
    password = data['password']

    # 1. Try DB Auth
    user = supabase.get_dashboard_user(username)
    
    if user:
        if check_password_hash(user['password_hash'], password):
            # Success
            token = jwt.encode({
                'user': username,
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
            }, Config.JWT_SECRET_KEY, algorithm="HS256")
            return jsonify({'token': token})
        else:
             return jsonify({'message': 'Invalid credentials'}), 401
    
    # 2. Fallback to Config Auth (for migration/backup)
    # Only if DB user not found (to prevent bypassing DB password by changing Config)
    if username == Config.DRIVER_USERNAME and password == Config.DRIVER_PASSWORD:
        # Auto-migrate? Or just allow login?
        # Let's allow login but maybe prompt to set up DB user?
        # For seamless UX, let's allow it. 
        # Ideally, we should create the DB user now to migrate them? 
        # No, let's keep it simple.
        token = jwt.encode({
            'user': username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, Config.JWT_SECRET_KEY, algorithm="HS256")
        return jsonify({'token': token})

    return jsonify({'message': 'Invalid credentials'}), 401

@dashboard_bp.route('/change-password', methods=['POST'])
def change_password():
    data = request.json
    username = data.get('username')
    old_password = data.get('old_password')
    new_password = data.get('new_password')
    
    if not all([username, old_password, new_password]):
         return jsonify({'message': 'Missing fields'}), 400

    # Verify old password
    user = supabase.get_dashboard_user(username)
    if user:
        if not check_password_hash(user['password_hash'], old_password):
             return jsonify({'message': 'Incorrect old password'}), 401
    else:
        # If user not in DB but matches Config
        if username == Config.DRIVER_USERNAME and old_password == Config.DRIVER_PASSWORD:
             # This is a first-time setup/migration
             pass
        else:
             return jsonify({'message': 'Incorrect old password'}), 401

    # Update Password (Create user if didn't exist)
    new_hash = generate_password_hash(new_password)
    
    if user:
        supabase.update_dashboard_password(username, new_hash)
    else:
        supabase.create_dashboard_user(username, new_hash)
        
    return jsonify({'status': 'success', 'message': 'Password updated successfully'})

@dashboard_bp.route('/conversations', methods=['GET'])
def get_conversations():
    conversations = supabase.get_all_conversations()
    return jsonify({'data': conversations})

@dashboard_bp.route('/conversation/<conv_id>/messages', methods=['GET'])
def get_messages(conv_id):
    messages = supabase.get_messages_by_conversation(conv_id)
    return jsonify({'data': messages})

@dashboard_bp.route('/conversation/<conv_id>/toggle-ai', methods=['PUT'])
def toggle_ai(conv_id):
    data = request.json
    enabled = data.get('ai_enabled', True)
    # Update DB
@dashboard_bp.route('/whatsapp/send', methods=['POST'])
def send_message():
    data = request.json
    conversation_id = data.get('conversation_id')
    message = data.get('message')
    to_phone = data.get('to_phone')

    if not all([conversation_id, message, to_phone]):
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        from services.twilio_service import TwilioService
        twilio = TwilioService()
        
        # Send via Twilio
        twilio.send_text_message(to_phone, message)
        
        # Save to Database
        msg_data = {
            'conversation_id': conversation_id,
            'sender': 'driver',  # or 'admin'
            'message_text': message,
            'timestamp': datetime.datetime.utcnow().isoformat()
        }
        supabase.save_message(msg_data)
        
        return jsonify({'status': 'success', 'data': msg_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
