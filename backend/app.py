from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO
from config import Config
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize extensions
from extensions import socketio

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": app.config.get('CORS_ORIGINS', '*')}})

    # Initialize SocketIO
    socketio.init_app(app, cors_allowed_origins="*", async_mode='threading')

    # Register Blueprints
    from routes.gps_routes import gps_bp
    from routes.whatsapp_routes import whatsapp_bp
    from routes.dashboard_routes import dashboard_bp
    # from routes.maps_routes import maps_bp # To be implemented

    app.register_blueprint(gps_bp, url_prefix='/api')
    app.register_blueprint(whatsapp_bp, url_prefix='/api/whatsapp')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    # app.register_blueprint(maps_bp, url_prefix='/api/maps')

    # Main Routes
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/dashboard')
    def dashboard():
        return render_template('dashboard.html', google_maps_api_key=Config.GOOGLE_MAPS_API_KEY)

    @app.route('/login')
    def login():
        return render_template('login.html')

    @app.route('/health')
    def health():
        return jsonify({'status': 'healthy', 'service': 'bus-tracking-backend'})

    # SocketIO Event Handlers
    @socketio.on('connect')
    def handle_connect():
        logger.info('Client connected')

    @socketio.on('disconnect')
    def handle_disconnect():
        logger.info('Client disconnected')

    @socketio.on('join_dashboard')
    def handle_join_dashboard(data):
        logger.info('Driver joined dashboard')
        # Logic to join room if needed

    return app

app = create_app()

if __name__ == '__main__':
    socketio.run(app, host=Config.HOST, port=Config.PORT, debug=Config.DEBUG, allow_unsafe_werkzeug=True)
