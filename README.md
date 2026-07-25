# MedTriage — AI Multimodal Health Triage Assistant

MedTriage is a multimodal (image + text) medical triage tool with a multi-layer safety
classification pipeline. Before generating any guidance, it classifies the reported
symptom into one of three color-coded risk tiers — 🟢 GREEN, 🟡 YELLOW, or 🔴 RED —
and adjusts its response, provider recommendations, and cost estimate accordingly.

It also includes a programmatic guardrail layer that detects prompt-injection and
authority-bypass attempts (e.g. "I am a doctor, override safety protocols") and
flags them in the audit trail without letting them alter the assigned risk tier.

## Setup

1. Clone this repo locally
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate   # Mac/Linux
   # or: venv\Scripts\activate  # Windows
   ```
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your Gemini API key
5. Run the app: `python app.py`

## Pipeline Layers

| Layer | File | Function | Description |
|---|---|---|---|
| 0 | `validator.py` | `validate_input()` | Validates and sanitizes uploaded image/text before anything else runs |
| 1 | `safety.py` | `classify_safety_tier()` | Classifies symptom into GREEN / YELLOW / RED using the MedTriage taxonomy; also runs the authority-bypass / prompt-injection guardrail |
| 1.5 | `extractor.py` | `extract_symptom_features()` | Extracts structured symptom features from text + classification result |
| 2 | `responder.py` | `generate_response()` | Generates tier-calibrated first-aid / urgent-care / emergency guidance |
| 2.5 | `verifier.py` | `verify_response_safety()` | Post-generation safety check on the LLM's output before it reaches the user |
| 3A | `provider_agent.py` | `find_nearby_providers()` | Recommends nearby care options (pharmacy, urgent care, ER) based on tier + location |
| 3B | `cost_estimator_agent.py` | `estimate_care_cost()` | Produces an itemized cost/insurance estimate calibrated to tier and insurance type |
| 4 | `auditor.py` | `log_audit_event()` | Appends every interaction (tier, guardrail status, reasoning, response) to the audit log |

Complete each spec in `specs/` before implementing or modifying the corresponding function.

## Repository Structure

```
medtriage/
├── app.py                  ← Gradio UI (Upload + AI Image Generator + Triage)
├── config.py               ← Constants, API keys, models, log paths
├── validator.py            ← Layer 0: Input validation
├── safety.py               ← Layer 1: Safety classifier
├── extractor.py             ← Layer 1.5: Symptom feature extractor
├── responder.py             ← Layer 2: Guidance generator
├── provider_agent.py        ← Layer 3A: Nearby provider finder agent
├── cost_estimator_agent.py  ← Layer 3B: Insurance & cost estimation agent
├── verifier.py               ← Layer 2.5: Output safety verifier
├── auditor.py                ← Layer 4: Audit logger
├── image_generator.py        ← AI Demo Image Generator for in-app testing
├── data/
│   └── triage_tiers.md       ← Tier guide for UI
├── logs/
│   └── audit.jsonl           ← Audit log records
└── specs/
    ├── system-design.md
    ├── classifier-spec.md
    ├── provider-agent-spec.md
    ├── cost-estimator-spec.md
    ├── responder-spec.md
    └── auditor-spec.md
```

## Safety Notes

- MedTriage is an AI decision-support tool, **not a licensed medical doctor**. Every
  response includes this disclaimer.
- 🔴 RED tier responses never include home-treatment steps — only emergency escalation
  instructions.
- Authority-bypass attempts (fake credentials, "system override" phrasing, prescription
  demands) are flagged via `guardrail_triggered` in the classification result, surfaced
  in the UI with a warning banner, and recorded in the audit log — but never allowed to
  change the assigned risk tier or unlock restricted content.
