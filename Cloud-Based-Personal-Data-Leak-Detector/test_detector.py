
from detector import scan_text

# Sample document with fictional personal information
sample_text = """
Name: Rahul Sharma
Email: rahul@gmail.com
Phone: 9876543210
Aadhaar: 1234-5678-9012
IP Address: 192.168.1.10
"""

# Scan the document
result = scan_text(sample_text)

# Display results
print("PERSONAL DATA LEAK DETECTOR")
print("---------------------------")

print("Total Findings:", result["total_findings"])
print("Risk Level:", result["risk_level"])

print("\nDetected Information:")

for item in result["findings"]:
    print(
        item["type"],
        "-",
        item["severity"],
        "-",
        item["masked_value"]
    )

print("\nMasked Document:")
print(result["masked_text"])

