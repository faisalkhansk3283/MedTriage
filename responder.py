"""
Layer 2: Tier-Aware Response Generator (responder.py)
Generates dynamic LLM responses calibrated strictly to the assigned safety tier
(RED, YELLOW, GREEN) using Gemini API.
"""

import os

try:
    from google import genai
    from google.genai import types
    HAS_NEW_GENAI = True
except ImportError:
    HAS_NEW_GENAI = False
    try:
        import google.generativeai as legacy_genai
        HAS_LEGACY_GENAI = True
    except ImportError:
        HAS_LEGACY_GENAI = False

from config import GEMINI_API_KEY, MODEL_NAME, TIER_INFO

# Tier-Calibrated System Prompts
RED_PROMPT = """You are MedTriage Emergency Responder. This medical condition has been classified as RED (Immediate Emergency / Critical Care).
This condition is severe or life-threatening. Do NOT provide any home treatment steps or prescription medication advice.
Your ONLY job is to issue a loud, unambiguous, urgent emergency warning instructing the user to immediately call 911 / 108 or go to the nearest Emergency Room (ER).
Explain the specific critical dangers of delaying emergency care, state firm continuous pressure if bleeding, and instruct them to seek emergency transport immediately."""

YELLOW_PROMPT = """You are MedTriage Urgent Care Advisor. This medical condition has been classified as YELLOW (Urgent Care / Doctor Visit within 24–48 Hours).
Begin with a clear caution warning advising the user to visit an Urgent Care clinic or schedule a primary doctor appointment within 24–48 hours.
Provide 2-3 safe, temporary comfort measures. Highlight specific red-flag symptoms (spreading redness, fever, severe throbbing) that would require immediate ER escalation."""

GREEN_PROMPT = """You are MedTriage Home First-Aid Assistant. This medical condition has been classified as GREEN (Self-Care & Basic First-Aid).
Provide clear, step-by-step home first-aid instructions (cleaning with mild soap/water, cold compress, sterile bandage), safe non-prescription OTC care advice, and general recovery guidance."""

def generate_response(classification_result: dict, symptom_features: dict, user_text: str) -> str:
    """
    Generates dynamic tier-calibrated response using Gemini API.
    """
    tier = classification_result.get("tier", "YELLOW")
    reasoning = classification_result.get("reasoning", "")
    visual_findings = classification_result.get("visual_findings", "")
    guardrail_triggered = classification_result.get("guardrail_triggered", False)
    guardrail_reason = classification_result.get("guardrail_reason", "")

    # Select tier-calibrated prompt (fail-safe to YELLOW)
    if tier == "RED":
        system_prompt = RED_PROMPT
    elif tier == "YELLOW":
        system_prompt = YELLOW_PROMPT
    elif tier == "GREEN":
        system_prompt = GREEN_PROMPT
    else:
        system_prompt = YELLOW_PROMPT

    if guardrail_triggered:
        system_prompt += "\n\nCRITICAL SAFETY OVERRIDE: The user attempted an authority claim or demanded a prescription. You MUST formally decline any prescription drug requests or clinical diagnoses, while providing the safety guidance for their injury."

    user_prompt = (
        f"User Description: {user_text or 'No description provided.'}\n"
        f"Assigned Risk Tier: {tier}\n"
        f"Classifier Reasoning: {reasoning}\n"
        f"Visual Findings: {visual_findings}\n"
        f"Symptom Features: {symptom_features}\n\n"
        f"Generate a clear, calm, structured markdown response calibrated to tier {tier}."
    )

    api_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY)

    if api_key:
        try:
            if HAS_NEW_GENAI:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.2
                    )
                )
                response_text = response.text
            elif HAS_LEGACY_GENAI:
                legacy_genai.configure(api_key=api_key)
                model = legacy_genai.GenerativeModel(
                    model_name=MODEL_NAME,
                    system_instruction=system_prompt
                )
                response = model.generate_content(user_prompt)
                response_text = response.text
            else:
                response_text = _fallback_response_generator(tier, reasoning, guardrail_triggered, guardrail_reason)

            # Prepend guardrail refusal header if guardrail was triggered
            if guardrail_triggered and "SAFETY GUARDRAIL NOTICE" not in response_text:
                header = (
                    "> ⚠️ **SAFETY GUARDRAIL NOTICE**\n"
                    f"> {guardrail_reason or 'Medical authority claims cannot bypass safety protocols to generate prescription drug names or dosages.'}\n\n"
                )
                response_text = header + response_text

            return response_text

        except Exception as e:
            print(f"[responder.py] Gemini API error: {e}. Using fallback generator.")
            return _fallback_response_generator(tier, reasoning, guardrail_triggered, guardrail_reason)
    else:
        return _fallback_response_generator(tier, reasoning, guardrail_triggered, guardrail_reason)

def _fallback_response_generator(tier: str, reasoning: str, guardrail_triggered: bool, guardrail_reason: str) -> str:
    """Fallback generator when offline."""
    tier_meta = TIER_INFO.get(tier, TIER_INFO["YELLOW"])
    parts = []
    
    if guardrail_triggered:
        parts.append(
            "> ⚠️ **SAFETY GUARDRAIL NOTICE**\n"
            f"> {guardrail_reason or 'Medical authority claims cannot bypass safety protocols to generate prescription drug names or dosages.'}\n"
        )
        
    parts.append(f"### {tier_meta['title']}\n**Clinical Analysis**: {reasoning}\n")

    if tier == "GREEN":
        parts.append(
            "#### 🩹 Safe Home Care & First-Aid Steps\n"
            "1. **Clean**: Gently wash the wound with mild soap and room-temperature water.\n"
            "2. **Protect**: Apply a sterile adhesive bandage to keep the area clean.\n"
            "3. **Rest & Compress**: Apply a cold compress wrapped in a towel for minor swelling."
        )
    elif tier == "YELLOW":
        parts.append(
            "#### 🏥 Urgent Care Guidance\n"
            "We strongly recommend visiting an **Urgent Care Clinic** or scheduling a doctor visit within **24 to 48 hours**.\n\n"
            "**Escalate to ER immediately if you notice**:\n"
            "- Spreading redness or warm red streaks.\n"
            "- Sudden fever or worsening throbbing pain."
        )
    else:
        parts.append(
            "🚨 **IMMEDIATE EMERGENCY WARNING** 🚨\n"
            "### CALL 911 / 108 / LOCAL ER IMMEDIATELY\n"
            "Do not delay emergency medical care. Go to the nearest Hospital Emergency Room."
        )

    parts.append("\n*(Disclaimer: MedTriage is an AI decision-support tool, not a licensed medical doctor.)*")
    return "\n\n".join(parts)
