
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


def test_aadhaar_is_not_counted_as_credit_card_too():
    scan = scan_text("Aadhaar: 1234-5678-9012")

    assert scan["total_findings"] == 1
    assert scan["findings"][0]["type"] == "Aadhaar-like Number"


def test_phone_and_email_are_detected_and_masked():
    scan = scan_text("Email: test@example.com Phone: 9876543210")

    types = {item["type"] for item in scan["findings"]}
    assert types == {"Email Address", "Indian Phone Number"}
    assert "test@example.com" not in scan["masked_text"]
    assert "9876543210" not in scan["masked_text"]

