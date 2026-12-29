from flask_socketio import emit

class WebSocketService:
    def __init__(self, socketio):
        self.socketio = socketio

    def broadcast_gps_update(self, bus_data):
        """Broadcast GPS update to all connected dashboard clients"""
        # bus_data should include device_id, lat, lng, speed, address, timestamp
        self.socketio.emit('gps_update', bus_data)

    def broadcast_new_message(self, message_data):
        """Broadcast new WhatsApp message to dashboard"""
        # message_data includes conversation_id, sender, message_text, user_phone, timestamp
        self.socketio.emit('new_message', message_data)

    def broadcast_conversation_update(self, conversation_data):
        """Broadcast conversation status change"""
        self.socketio.emit('conversation_update', conversation_data)
