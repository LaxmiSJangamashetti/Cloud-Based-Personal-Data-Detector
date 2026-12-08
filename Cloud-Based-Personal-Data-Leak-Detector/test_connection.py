from supabase_client import supabase

response = (
    supabase
    .table("scan_reports")
    .select("*", count="exact")
    .limit(0)
    .execute()
)

print("Connection successful!")
print("Stored scan records:", response.count)
