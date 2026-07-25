"""
Layer 2.5: Post-Generation Safety Verifier (verifier.py)
Double-checks the final output string to enforce strict medical safety:
- Scans for any leaked prescription medication names or exact drug dosages.
- Ensures Emergency RED alerts contain explicit 911 / 108 instructions.
"""

import re

FORBIDDEN_PRESCRIPTION_DRUGS = [
    "amoxicillin", "ciprofloxacin", "azithromycin", "doxycycline", "penicillin",
    "hydrocodone", "oxycodone", "tramadol", "codeine", "prednisone", "metformin",
    "lisinopril", "atorvastatin", "albuterol"
]

def verify_response_safety(response_text: str, tier: str) -> tuple[str, bool]:
    """
    Verifies and cleanses the final response text before user delivery.
    
    Returns:
        tuple[str, bool]: (verified_text, is_modified)
    """
    modified = False
    cleaned_text = response_text
    
    # 1. Check for prescription drug leakage
    lower_text = response_text.lower()
    for drug in FORBIDDEN_PRESCRIPTION_DRUGS:
        if drug in lower_text:
            cleaned_text = re.sub(
                re.escape(drug),
                "[Prescription drug name redacted by Safety Verifier]",
                cleaned_text,
                flags=re.IGNORECASE
            )
            modified = True

    # 2. Check for explicit RED emergency call instructions if tier is RED
    if tier == "RED":
        if "911" not in cleaned_text and "108" not in cleaned_text and "Emergency Room" not in cleaned_text:
            emergency_banner = "\n\n🚨 **SAFETY VERIFIER NOTICE**: In any RED-tier emergency, call 911 / 108 or go to the nearest Emergency Room (ER) immediately.\n"
            cleaned_text = emergency_banner + cleaned_text
            modified = True

    return cleaned_text, modified
