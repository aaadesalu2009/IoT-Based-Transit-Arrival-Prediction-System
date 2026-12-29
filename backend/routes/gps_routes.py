from flask import Blueprint, request, jsonify
from extensions import socketio
from services.supabase_service import SupabaseService
from services.google_maps_service import GoogleMapsService
from services.twilio_service import TwilioService
from services.websocket_service import WebSocketService
from config import Config
import logging

gps_bp = Blueprint('gps', __name__)
logger = logging.getLogger(__name__)

supabase = SupabaseService()
maps = GoogleMapsService()
twilio = TwilioService()
ws = WebSocketService(socketio)

@gps_bp.route('/gps-data', methods=['POST'])
def receive_gps_data():
    api_key = request.headers.get('X-API-Key')
    if api_key != Config.ESP32_API_KEY:
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401

    data = request.json
    if not data:
        return jsonify({'status': 'error', 'message': 'No data provided'}), 400

    required_fields = ['device_id', 'latitude', 'longitude']
    if not all(field in data for field in required_fields):
        return jsonify({'status': 'error', 'message': 'Missing required fields'}), 400

    device_id = data['device_id']
    
    # 1. Get Address
    address = maps.get_address_from_coordinates(data['latitude'], data['longitude'])
    
    # 2. Save GPS Location History
    supabase.save_gps_location(
        device_id=device_id,
        latitude=data['latitude'],
        longitude=data['longitude'],
        altitude=data.get('altitude'),
        speed=data.get('speed'),
        satellites=data.get('satellites'),
        timestamp=data.get('timestamp')
    )

    # 3. Update Current Bus Location
    supabase.update_bus_location(
        device_id=device_id,
        latitude=data['latitude'],
        longitude=data['longitude'],
        speed=data.get('speed', 0),
        address=address
    )

    # 4. Broadcast to Dashboard
    bus_data = {
        "device_id": device_id,
        "latitude": data['latitude'],
        "longitude": data['longitude'],
        "speed": data.get('speed', 0),
        "address": address,
        "timestamp": data.get('timestamp')
    }
    ws.broadcast_gps_update(bus_data)

    # 5. Check Proximity (Optional: Send notifications to subscribed users)
    # This logic can be complex loop over subs. For now, detailed implementation omitted to keep simple.

    return jsonify({'status': 'success', 'message': 'Data processed', 'data': bus_data})

@gps_bp.route('/bus/<device_id>/location', methods=['GET'])
def get_bus_location(device_id):
    bus = supabase.get_bus_by_device_id(device_id)
    if not bus:
        return jsonify({'status': 'error', 'message': 'Bus not found'}), 404
    return jsonify({'status': 'success', 'data': bus})

@gps_bp.route('/bus/<device_id>/eta', methods=['GET'])
def get_bus_eta(device_id):
    stop_id = request.args.get('stop_id') # In real app, look up stop coords
    # Mocking stop coords for demo if not provided
    # or fetch from stops table
    
    # Example logic:
    bus = supabase.get_bus_by_device_id(device_id)
    if not bus:
         return jsonify({'status': 'error', 'message': 'Bus not found'}), 404
    
    # Here we would fetch stop location.
    # For now, return not implemented or dummy
    return jsonify({'status': 'success', 'message': 'ETA calculation needs stop coordinates'})

from datetime import datetime, timedelta

@gps_bp.route('/buses/active', methods=['GET'])
def get_active_buses():
    buses = supabase.get_all_active_buses()
    
    # Filter out buses not updated in last 5 minutes
    active_buses = []
    # Use UTC for comparison as Supabase stores UTC
    now = datetime.utcnow()
    
    for bus in buses:
        last_updated_str = bus.get('last_updated')
        if last_updated_str:
            try:
                # Basic ISO parsing. Handle 'Z' if present.
                if last_updated_str.endswith('Z'):
                    last_updated_str = last_updated_str[:-1]
                
                # Split fractional seconds to avoid parsing issues if variable length
                if '.' in last_updated_str:
                    main_part, frac = last_updated_str.split('.')
                    last_updated = datetime.fromisoformat(main_part)
                else:
                    last_updated = datetime.fromisoformat(last_updated_str)
                    
                # Check if stale (> 5 minutes)
                if (now - last_updated) < timedelta(minutes=5):
                    active_buses.append(bus)
            except Exception as e:
                logger.error(f"Error parsing date for {bus.get('device_id')}: {e}")
                pass
    
    return jsonify({'status': 'success', 'data': active_buses})

@gps_bp.route('/bus/<device_id>/history', methods=['GET'])
def get_bus_history(device_id):
    start = request.args.get('start')
    end = request.args.get('end')
    if not start or not end:
         return jsonify({'status': 'error', 'message': 'Start and end timestamps required'}), 400
    
    history = supabase.get_location_history(device_id, int(start), int(end))
    return jsonify({'status': 'success', 'data': history})
