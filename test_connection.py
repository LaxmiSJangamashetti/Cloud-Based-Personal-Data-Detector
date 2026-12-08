
from supabase_client import supabase

# Fetch records from scan_reports table
response = (
    supabase
    .table("scan_reports")
    .select("*")
    .limit(5)
    .execute()
)

# Display the result
print("Connection successful!")
print("Database records:", response.data)
