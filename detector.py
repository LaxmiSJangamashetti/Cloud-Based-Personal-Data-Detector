
import re

# Patterns used to identify sensitive information
PATTERNS = {
    "Email Address": {
        "pattern": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "severity": "Medium"
    },

    "Aadhaar-like Number": {
        "pattern": r"(?<!\d)(?:\d{4}[- ]?){2}\d{4}(?!\d)",
        "severity": "High"
    },

    "Indian Phone Number": {
        "pattern": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
        "severity": "Medium"
    },

    "Credit Card-like Number": {
        "pattern": r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)",
        "severity": "High"
    },

    "IP Address": {
        "pattern": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        "severity": "Low"
    }
}


# Mask the detected sensitive information
def mask_data(value, data_type):

    if data_type == "Email Address":
        name, domain = value.split("@", 1)
        return name[0] + "****@" + domain

    if data_type == "Aadhaar-like Number":
        return "XXXX-XXXX-" + re.sub(r"\D", "", value)[-4:]

    if data_type == "Indian Phone Number":
        return "******" + re.sub(r"\D", "", value)[-4:]

    if data_type == "Credit Card-like Number":
        return "XXXX-XXXX-XXXX-" + re.sub(r"\D", "", value)[-4:]

    if data_type == "IP Address":
        return "***.***.***.***"

    return "****"


# Scan the document for sensitive information
def scan_text(text):
    matches = []

    for data_type, details in PATTERNS.items():
        for match in re.finditer(details["pattern"], text):
            matches.append({
                "start": match.start(),
                "end": match.end(),
                "value": match.group(),
                "type": data_type,
                "severity": details["severity"],
            })

    matches.sort(key=lambda item: (item["start"], -(item["end"] - item["start"])))

    findings = []
    replacements = []
    previous_end = -1

    for match in matches:
        if match["start"] < previous_end:
            continue

        masked_value = mask_data(match["value"], match["type"])
        findings.append({
            "type": match["type"],
            "severity": match["severity"],
            "masked_value": masked_value,
        })
        replacements.append((
            match["start"],
            match["end"],
            masked_value,
        ))
        previous_end = match["end"]

    # Mask the original text without changing match positions
    masked_text = text

    for start, end, replacement in sorted(
        replacements,
        reverse=True
    ):
        masked_text = (
            masked_text[:start]
            + replacement
            + masked_text[end:]
        )

    # Calculate risk level
    high_count = sum(
        1 for item in findings
        if item["severity"] == "High"
    )

    medium_count = sum(
        1 for item in findings
        if item["severity"] == "Medium"
    )

    if high_count > 0:
        risk_level = "High"
    elif medium_count > 0:
        risk_level = "Medium"
    elif findings:
        risk_level = "Low"
    else:
        risk_level = "Low"

    return {
        "findings": findings,
        "total_findings": len(findings),
        "risk_level": risk_level,
        "masked_text": masked_text
    }
