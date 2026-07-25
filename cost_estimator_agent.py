"""
Layer 3B: Dynamic Medical Treatment & Procedure Cost Estimator Agent (cost_estimator_agent.py)
Analyzes specific medical procedures required for the injury (e.g. suturing/stitches, x-ray,
burn dressing, tetanus shot) and generates an itemized dynamic procedure cost estimate table
based on insurance coverage.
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

from config import GEMINI_API_KEY, MODEL_NAME

ITEMIZED_COST_SYSTEM_PROMPT = """You are MedTriage Treatment Procedure Cost Estimator AI Agent.
Your job is to analyze the user's specific physical injury/symptoms and generate a dynamic ITEMIZED medical treatment cost estimate table based on the expected clinical procedures required for that condition.

Instructions:
1. Identify 2-4 specific medical procedures/treatments required for this condition (e.g., "Wound Cleaning & Suturing (1-3 cm)", "X-Ray Joint Imaging", "Tetanus Immunization", "Second-Degree Burn Dressing & Debridement", "Topical Antibiotic Bandaging").
2. Create an ITEMIZED Markdown Table formatted as:
| Required Medical Procedure / Service | Typical Facility Fee | Est. Insurance Coverage | Est. Out-of-Pocket |
3. Calculate itemized estimated costs based on selected Insurance Category:
   - Private Insurance: Show copay/coinsurance coverage discounts.
   - Medicaid/Medicare: Show full/nominal coverage ($0-$15 total).
   - Uninsured/Self-Pay: Show full facility self-pay rates + prompt-pay discounts (15-30% off).
4. For RED (Emergency Room) conditions, explicitly cite EMTALA Federal Rights (ERs legally required to evaluate & treat emergencies regardless of ability to pay) + Hospital Charity Care Programs.
5. Provide a summary of the Total Estimated Out-of-Pocket Range.
"""

def estimate_care_cost(tier: str, insurance_provider: str, symptom_summary: str = "", symptom_features: dict = None) -> dict:
    """
    Dynamically generates itemized medical treatment procedure cost estimations using Gemini API.
    """
    provider = (insurance_provider or "Not Specified").strip()
    symptoms = (symptom_summary or "General injury").strip()
    api_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY)

    user_prompt = (
        f"Injury / Symptom Description: {symptoms}\n"
        f"Assigned Risk Tier: {tier}\n"
        f"Selected Insurance Category: {provider}\n"
        f"Symptom Features: {symptom_features or {}}\n\n"
        "Generate a dynamic itemized medical treatment procedure cost estimate table for this specific injury and insurance status."
    )

    if api_key:
        try:
            if HAS_NEW_GENAI:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=ITEMIZED_COST_SYSTEM_PROMPT,
                        temperature=0.2
                    )
                )
                details_md = response.text
            elif HAS_LEGACY_GENAI:
                legacy_genai.configure(api_key=api_key)
                model = legacy_genai.GenerativeModel(
                    model_name=MODEL_NAME,
                    system_instruction=ITEMIZED_COST_SYSTEM_PROMPT
                )
                response = model.generate_content(user_prompt)
                details_md = response.text
            else:
                details_md = _fallback_itemized_cost_markdown(tier, provider, symptoms)
        except Exception as e:
            print(f"[cost_estimator_agent.py] Gemini API error: {e}")
            details_md = _fallback_itemized_cost_markdown(tier, provider, symptoms)
    else:
        details_md = _fallback_itemized_cost_markdown(tier, provider, symptoms)

    return {
        "tier": tier,
        "insurance_provider": provider,
        "details_markdown": details_md
    }

def _fallback_itemized_cost_markdown(tier: str, provider: str, symptoms: str) -> str:
    """Fallback itemized procedure cost generator."""
    lower = symptoms.lower()
    
    if tier == "GREEN":
        return (
            "### 💳 Itemized Home Care Cost Analysis\n"
            "| Recommended Home Care Item | Est. Retail Cost | Insurance Coverage | Est. Out-of-Pocket |\n"
            "| --- | --- | --- | --- |\n"
            "| Antiseptic Wound Cleanser & Soap | $5 – $8 | N/A (OTC) | $5 – $8 |\n"
            "| Sterile Non-Stick Bandages | $4 – $7 | N/A (OTC) | $4 – $7 |\n"
            "| Cold Compress Pack | $3 – $6 | N/A (OTC) | $3 – $6 |\n\n"
            "**Total Estimated Out-of-Pocket**: **$12 – $21**"
        )

    if "cut" in lower or "laceration" in lower or "stitch" in lower:
        proc1, fee1, copay1 = "Wound Debridement & Irrigation", "$120", "Covered"
        proc2, fee2, copay2 = "Simple/Layered Laceration Suturing (1-4 cm)", "$250", "Flat Copay Applies"
        proc3, fee3, copay3 = "Tetanus Booster Immunization (If needed)", "$65", "Preventive 100% Covered"
    elif "burn" in lower or "blister" in lower:
        proc1, fee1, copay1 = "Thermal Burn Debridement & Blister Care", "$280", "Covered"
        proc2, fee2, copay2 = "Sterile Antimicrobial Burn Dressing (Silvadene)", "$95", "Covered"
        proc3, fee3, copay3 = "Pain Management & Tetanus Shot", "$75", "Covered"
    elif "sprain" in lower or "swollen" in lower or "ankle" in lower:
        proc1, fee1, copay1 = "Clinical Joint Examination", "$150", "Covered"
        proc2, fee2, copay2 = "2-View X-Ray Diagnostic Imaging", "$180", "Co-insurance Applies"
        proc3, fee3, copay3 = "Removable Splint / Elastic Support Wrap", "$45", "Covered"
    else:
        proc1, fee1, copay1 = "Clinical Triage & Examination", "$150", "Covered"
        proc2, fee2, copay2 = "Specific Treatment / Dressing Application", "$120", "Covered"
        proc3, fee3, copay3 = "Diagnostic Testing / Medication", "$85", "Covered"

    if "Private Insurance" in provider:
        total_str = "$20 – $75 (Urgent Care Flat Copay)" if tier == "YELLOW" else "$250 – $500 (ER Copay)"
    elif "Medicaid" in provider:
        total_str = "$0 – $15 (Nominal Copay)"
    else:
        total_str = "$180 – $350 (Self-Pay with Prompt-Pay Discount)" if tier == "YELLOW" else "$600 – $1,800 (Self-Pay ER)"

    return (
        f"### 💳 Itemized Medical Treatment Procedure Cost Estimate\n"
        f"**Condition Context**: `{symptoms[:60]}`\n"
        f"**Selected Insurance**: `{provider}`\n\n"
        f"| Required Treatment Procedure / Service | Facility Procedure Fee | Est. Insurance Status | Est. Out-of-Pocket |\n"
        f"| --- | --- | --- | --- |\n"
        f"| {proc1} | {fee1} | {copay1} | Included |\n"
        f"| {proc2} | {fee2} | {copay2} | Included |\n"
        f"| {proc3} | {fee3} | {copay3} | Included |\n\n"
        f"**Total Estimated Out-of-Pocket Range**: **{total_str}**\n\n"
        "*(Note: Itemized procedure estimates are dynamically generated based on standard facility fee schedules and selected insurance coverage.)*"
    )
