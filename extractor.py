"""
Layer 1.5: Symptom & Red-Flag Feature Extractor (extractor.py)
Extracts structured clinical symptoms (body part, pain level, duration, red flags)
to ensure comprehensive context for decision support.
"""

import re

def extract_symptom_features(text_description: str, classification_result: dict) -> dict:
    """
    Extracts structured features from text description and classification results.
    """
    text = (text_description or "").lower()
    
    # Body part extraction
    body_parts = ["finger", "hand", "arm", "forearm", "leg", "foot", "toe", "eye", "face", "skin", "chest", "head", "neck", "back"]
    detected_parts = [bp for bp in body_parts if bp in text]
    body_part = ", ".join(detected_parts) if detected_parts else "General / Unspecified"
    
    # Pain level (e.g. "pain 8/10", "pain level 5", "severe pain")
    pain_match = re.search(r"pain\s*(?:level)?\s*:?\s*(\d{1,2})\s*/?\s*10?", text)
    if pain_match:
        pain_level = f"{pain_match.group(1)}/10"
    elif "severe pain" in text:
        pain_level = "8/10 (Severe)"
    elif "mild pain" in text:
        pain_level = "2/10 (Mild)"
    else:
        pain_level = "Moderate / Unspecified"
        
    # Bleeding check
    if "uncontrolled bleeding" in text or "profuse bleeding" in text:
        bleeding_status = "Uncontrolled / Severe 🚨"
    elif "bleeding" in text or "bleed" in text:
        bleeding_status = "Controlled / Minor"
    else:
        bleeding_status = "None reported"

    # Fever check
    fever_present = "Yes" if ("fever" in text or "temperature" in text or "chills" in text) else "No"
    
    # Breathing difficulty check
    breathing_issue = "Yes 🚨" if ("shortness of breath" in text or "difficulty breathing" in text or "cannot breathe" in text) else "No"

    return {
        "body_part": body_part.title(),
        "pain_level": pain_level,
        "bleeding_status": bleeding_status,
        "fever_present": fever_present,
        "breathing_issue": breathing_issue,
        "visual_findings": classification_result.get("visual_findings", "None")
    }
