
import os
from dotenv import load_dotenv
from supabase import create_client

# Load credentials from .env file
load_dotenv()

# Get Supabase URL and secret key
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

# Check whether credentials are available
if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
    raise ValueError("Supabase credentials are missing!")

# Create Supabase connection
supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SECRET_KEY
)

print("Supabase connected successfully!")
