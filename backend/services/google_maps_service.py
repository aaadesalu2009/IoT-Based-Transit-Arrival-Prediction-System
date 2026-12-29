import googlemaps
from config import Config
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class GoogleMapsService:
    def __init__(self):
        self.api_key = Config.GOOGLE_MAPS_API_KEY
        if self.api_key:
            self.client = googlemaps.Client(key=self.api_key)
        else:
            logger.error("Google Maps API Key not set")
            self.client = None

    def calculate_eta(self, origin_lat, origin_lng, dest_lat, dest_lng):
        if not self.client: return None
        try:
            origins = [(origin_lat, origin_lng)]
            destinations = [(dest_lat, dest_lng)]
            
            # Request distance matrix with traffic info (defaults to 'now' if departure_time is provided)
            matrix = self.client.distance_matrix(origins, destinations, mode="driving", departure_time=datetime.now())
            
            if matrix['status'] == 'OK':
                element = matrix['rows'][0]['elements'][0]
                if element['status'] == 'OK':
                    return {
                        'distance_km': element['distance']['value'] / 1000.0,
                        'distance_text': element['distance']['text'],
                        'duration_minutes': element['duration']['value'] / 60.0,
                        'duration_text': element['duration']['text'],
                        # duration_in_traffic might effectively be same as duration with departure_time='now'
                        'duration_in_traffic_minutes': element.get('duration_in_traffic', element['duration'])['value'] / 60.0,
                        'duration_in_traffic_text': element.get('duration_in_traffic', element['duration'])['text']
                    }
            return None
        except Exception as e:
            logger.error(f"Error calculating ETA: {e}")
            return None

    def get_address_from_coordinates(self, latitude, longitude):
        if not self.client: return "Address unavailable"
        try:
            # reverse_geocode returns list of results
            results = self.client.reverse_geocode((latitude, longitude))
            if results:
                return results[0]['formatted_address']
            return "Unknown Location"
        except Exception as e:
            logger.error(f"Error geocoding: {e}")
            return "Error retrieving address"

    def get_coordinates_from_address(self, address):
        if not self.client: return None
        try:
            results = self.client.geocode(address)
            if results:
                location = results[0]['geometry']['location']
                return {'latitude': location['lat'], 'longitude': location['lng']}
            return None
        except Exception as e:
            logger.error(f"Error reverse geocoding: {e}")
            return None

    def generate_static_map_url(self, bus_lat, bus_lng, stop_lat=None, stop_lng=None, size='600x400'):
        # Construct URL manually as googlemaps python client doesn't strictly have a helper for static map URLs
        base_url = "https://maps.googleapis.com/maps/api/staticmap"
        markers = f"color:blue|label:B|{bus_lat},{bus_lng}"
        
        path_param = ""
        if stop_lat and stop_lng:
            markers += f"&markers=color:red|label:S|{stop_lat},{stop_lng}"
            # Add simple path (straight line) or could be encoded polyline if we had it
            # For static map, just showing markers is often enough, but let's try path=color:0x0000ff|weight:5|{bus_lat},{bus_lng}|{stop_lat},{stop_lng}
            path_param = f"&path=color:0x0000ff|weight:5|{bus_lat},{bus_lng}|{stop_lat},{stop_lng}"
            
        return f"{base_url}?center={bus_lat},{bus_lng}&zoom=14&size={size}&maptype=roadmap&markers={markers}{path_param}&key={self.api_key}"

    def get_route_directions(self, origin_lat, origin_lng, dest_lat, dest_lng):
        if not self.client: return None
        try:
            directions_result = self.client.directions(
                (origin_lat, origin_lng),
                (dest_lat, dest_lng),
                mode="driving",
                departure_time=datetime.now()
            )
            
            if directions_result:
                route = directions_result[0]
                leg = route['legs'][0]
                return {
                    'polyline': route['overview_polyline']['points'],
                    'steps': leg['steps'], # This might be too verbose, maybe filter?
                    'distance': leg['distance']['text'],
                    'duration': leg['duration']['text']
                }
            return None
        except Exception as e:
            logger.error(f"Error getting directions: {e}")
            return None

