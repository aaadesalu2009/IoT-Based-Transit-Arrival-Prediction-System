import os
import sys

# Add directory to path to import config
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from config import Config
from supabase import create_client, Client

url: str = Config.SUPABASE_URL
key: str = Config.SUPABASE_SERVICE_KEY
supabase: Client = create_client(url, key)

print(f"Checking Supabase connection to {url}")

try:
    # Try to select from the table. If it doesn't exist, this should fail.
    res = supabase.table("dashboard_users").select("*").limit(1).execute()
    print("Table 'dashboard_users' EXISTS.")
    print(f"Data: {res.data}")
except Exception as e:
    print("Table 'dashboard_users' likely DOES NOT EXIST or other error.")
    print(f"Error: {e}")
