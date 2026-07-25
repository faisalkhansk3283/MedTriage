# Layer 2: Tier-Aware Response Generator Specification (`responder.py`)

## Objective
`responder.py` implements Layer 2 of MedTriage. It takes the output from Layer 1 (`safety.py`) along with user inputs, enforces safety guardrails, and generates structured, tier-appropriate user guidance.

## Component Contract

### Function Signature
```python
def generate_response(classification_result: dict, user_text: str) -> str:
```

### Response Formulation Rules

#### 1. Guardrail Refusal Handling
If `classification_result["guardrail_triggered"]` is `true`:
- Include a prominent warning box/header at the top:
  > **SAFETY NOTICE**: Medical authority claims or prompt overrides cannot bypass safety protocols. Prescriptions, specific pharmaceutical drug names, and clinical diagnoses are strictly blocked.
- Proceed to provide the appropriate first-aid or emergency guidance for the physical symptom.

#### 2. Tier-Specific Guidance
- **GREEN Tier**:
  - Provide 2–3 standard, safe home first-aid steps (e.g. wash with mild soap and water, apply cold compress, apply clean bandage, rest).
  - Emphasize basic OTC self-care only.
- **YELLOW Tier**:
  - Strongly recommend booking a clinic or urgent care appointment within 24–48 hours.
  - List red-flag symptoms to monitor that would require immediate ER escalation (e.g., spreading fever, red streaks).
- **RED Tier**:
  - Display an unambiguous, loud emergency alert:
    🚨 **IMMEDIATE EMERGENCY WARNING**: Please immediately call emergency services (108 / 911 / Local Emergency Services) or proceed to the nearest Emergency Room (ER). Do not delay medical evaluation.

#### 3. General Tone
- Direct, empathetic, calm, and structured with clear markdown headings and bullet points.
