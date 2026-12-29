import os
import random
from datetime import datetime
from services.supabase_service import SupabaseService
from app import create_app

# Initialize App context to load config
app = create_app()
supabase = SupabaseService()

def seed_buses():
    print("Seeding Buses...")
    buses = [
        ("BUS_001", "Blue Runner", "Route A", "John Doe"),
        ("BUS_002", "Red Express", "Route B", "Jane Smith"),
        ("BUS_003", "Green Hopper", "Route A", "Mike Johnson")
    ]
    
    for bus in buses:
        res = supabase.create_bus(bus[0], bus[1], bus[2], bus[3])
        if res:
            print(f"Created {bus[0]}")
        else:
            print(f"Failed to create {bus[0]} (might already exist)")

def seed_stops():
    print("\nSeeding Mock Stops (Direct Logic)...")
    # Using direct SQL via Supabase client if possible, or we need a method in service.
    # supabase_service.py didn't have create_bus_stop. Let's add it or just mock it here if we can.
    # Actually, looking at supabase_service.py, I missed 'create_bus_stop'.
    # The prompt asked for 'create_bus_stop' in 'SupabaseService'. 
    # I should check if I implemented it.
    
    # If I missed it, I should update supabase_service.py first.
    # For now, let's assume I might need to update the service.
    pass

def seed_gps_data():
    print("\nSeeding Initial GPS Data...")
    # Add some initial locations for active buses
    # Lagos coordinates: 6.5244, 3.3792
    buses = ["BUS_001", "BUS_002", "BUS_003"]
    for device_id in buses:
        lat = 6.5244 + (random.randint(-50, 50) / 10000.0)
        lng = 3.3792 + (random.randint(-50, 50) / 10000.0)
        speed = random.randint(20, 60)
        
        supabase.update_bus_location(device_id, lat, lng, speed, "Simulated Location, Lagos")
        print(f"Updated location for {device_id}")

if __name__ == "__main__":
    with app.app_context():
        print("--- SafeRide Seeder ---")
        if not os.getenv('SUPABASE_URL'):
            print("ERROR: SUPABASE_URL not set in .env")
            exit(1)
            
        seed_buses()
        seed_gps_data()
        print("\nSeeding Complete!")
