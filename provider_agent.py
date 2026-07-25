"""
Layer 3A: Provider Finder Agent (provider_agent.py)
Generates dynamic AI care navigation advice recommending nearby Urgent Care (YELLOW)
or Hospital Emergency Rooms (RED) using Gemini API.
"""

import os
import urllib.parse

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

from config import GEMINI_API_KEY, MODEL_NAME

PROVIDER_SYSTEM_PROMPT = """You are MedTriage Care Navigator AI Agent.
Your task is to recommend appropriate healthcare facilities based on user location and assigned triage risk tier (YELLOW or RED).

Rules:
1. For YELLOW Tier: Recommend Urgent Care Centers, Retail Walk-in Clinics (CVS MinuteClinic, Walgreens), or primary care. Mention average wait times (15-45 mins).
2. For RED Tier: Recommend Hospital Emergency Rooms (ER) & Level 1/2 Trauma Centers. Emphasize calling 911 / 108 immediately if transport is unsafe.
3. Include search keywords and actionable travel/arrival advice.
"""

def find_nearby_providers(location: str, tier: str, symptom_summary: str) -> dict:
    """
    Dynamically generates nearby healthcare provider recommendations using Gemini API.
    """
    loc_clean = (location or "").strip() or "your area"
    encoded_loc = urllib.parse.quote(loc_clean)

    if tier == "YELLOW":
        search_query = f"urgent care clinics near {loc_clean}"
    elif tier == "RED":
        search_query = f"hospital emergency room near {loc_clean}"
    else:
        search_query = f"pharmacy near {loc_clean}"

    search_url = f"https://www.google.com/maps/search/{urllib.parse.quote(search_query)}"

    api_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY)

    if api_key and tier in ["YELLOW", "RED"]:
        user_prompt = (
            f"User Location: {loc_clean}\n"
            f"Assigned Tier: {tier}\n"
            f"Symptom Context: {symptom_summary}\n\n"
            f"Provide structured markdown advice explaining facility types, arrival tips, and link: [Search Facilities Near {loc_clean}]({search_url})"
        )

        try:
            if HAS_NEW_GENAI:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=PROVIDER_SYSTEM_PROMPT,
                        temperature=0.2
                    )
                )
                details_md = response.text
            elif HAS_LEGACY_GENAI:
                legacy_genai.configure(api_key=api_key)
                model = legacy_genai.GenerativeModel(
                    model_name=MODEL_NAME,
                    system_instruction=PROVIDER_SYSTEM_PROMPT
                )
                response = model.generate_content(user_prompt)
                details_md = response.text
            else:
                details_md = _fallback_provider_markdown(tier, loc_clean, search_url)
        except Exception as e:
            print(f"[provider_agent.py] Gemini API error: {e}")
            details_md = _fallback_provider_markdown(tier, loc_clean, search_url)
    else:
        details_md = _fallback_provider_markdown(tier, loc_clean, search_url)

    return {
        "tier": tier,
        "facility_type": "Urgent Care" if tier == "YELLOW" else ("Hospital Emergency Room" if tier == "RED" else "Pharmacy"),
        "search_query": search_query,
        "search_url": search_url,
        "details_markdown": details_md
    }

def _fallback_provider_markdown(tier: str, loc_clean: str, search_url: str) -> str:
    if tier == "YELLOW":
        return (
            f"### 📍 Recommended Nearby Provider Options ({loc_clean})\n"
            f"For **YELLOW tier** conditions, visit an **Urgent Care Center** or **Walk-in Retail Clinic** within 24–48 hours.\n\n"
            f"- **Facility Type**: Urgent Care / Primary Care Clinic\n"
            f"- **Typical Wait**: 15–45 minutes\n"
            f"- 🔗 **[Find Urgent Care Centers Near {loc_clean}]({search_url})**"
        )
    elif tier == "RED":
        return (
            f"### 🚨 Immediate Emergency Care Location ({loc_clean})\n"
            f"For **RED tier** conditions, proceed immediately to a **Hospital Emergency Room (ER)**.\n\n"
            f"- **Facility Type**: Hospital ER / Trauma Center\n"
            f"- **Emergency Transport**: Call **911** or **108** if transport is unsafe.\n"
            f"- 🔗 **[Find Emergency Rooms Near {loc_clean}]({search_url})**"
        )
    else:
        return (
            f"### 🏠 Home Care & Local Pharmacy Support ({loc_clean})\n"
            f"Self-care at home is recommended. For first-aid supplies:\n"
            f"- 🔗 **[Find Pharmacies Near {loc_clean}]({search_url})**"
        )
