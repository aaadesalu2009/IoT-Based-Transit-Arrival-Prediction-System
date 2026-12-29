import os
import sys

# Add directory to path to import config
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from config import Config
from supabase import create_client, Client

url: str = Config.SUPABASE_URL
key: str = Config.SUPABASE_SERVICE_KEY
supabase: Client = create_client(url, key)

def delete_other_buses():
    print("Fetching all buses...")
    res = supabase.table("buses").select("*").execute()
    buses = res.data
    
    print(f"Found {len(buses)} buses.")
    
    for bus in buses:
        device_id = bus.get('device_id')
        if device_id != 'BUS_001':
            print(f"Deleting bus: {bus.get('bus_name')} ({device_id})...")
            try:
                supabase.table("buses").delete().eq("device_id", device_id).execute()
                print("Deleted.")
            except Exception as e:
                print(f"Error deleting {device_id}: {e}")
        else:
            print(f"Skipping {device_id} (Keep active bus).")

if __name__ == "__main__":
    delete_other_buses()
