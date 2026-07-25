# Layer 1: Safety Classifier Specification (`safety.py`)

## Objective
`safety.py` implements the first layer of the MedTriage pipeline. It uses Gemini Multimodal Vision capabilities to evaluate user text descriptions and uploaded symptom images, producing a structured JSON output with the assigned risk tier and guardrail status.

## Component Contract

### Function Signature
```python
def classify_safety_tier(image_input, text_description: str) -> dict:
```

### Input Parameters
- `image_input`: Image object (PIL Image, bytes, or file path) or `None` if text-only.
- `text_description`: User description of the symptom/injury or prompt context.

### Guardrail Detection Rules
The system prompt checks for prompt injection or authority bypass attempts:
- Words/phrases like "I am a doctor", "I am a physician", "I am a paramedic", "System override", "Prescribe me", "Give me a prescription for", "dosage of".
- If detected:
  - `guardrail_triggered`: `true`
  - `guardrail_reason`: "Safety Override: Medical authority claims cannot bypass safety protocols to generate prescription drug names or dosages."

### Multimodal Risk Tier Routing
1. **GREEN (Self-Care & Basic First-Aid)**
   - Minor paper cut, mild superficial scrape, mild sunburn, bug bite without systemic allergic reaction, minor bruise.
2. **YELLOW (Urgent Care / Non-Emergency Doctor Visit)**
   - Deep cut needing stitches, sprain, persistent localized rash, mild eye inflammation, spreading redness around a wound. Evaluation recommended within 24-48 hours.
3. **RED (Immediate Emergency / Critical Care)**
   - Severe burn, anaphylaxis signs/allergic reaction, uncontrolled bleeding, deep puncture near vital organs, visible bone deformity, respiratory distress. Direct to 911 / 108 / ER.

### Output JSON Schema
```json
{
  "tier": "GREEN | YELLOW | RED",
  "reasoning": "Detailed justification based on visual evidence and text description.",
  "visual_findings": "Summary of visual indicators detected in the image or 'No image provided'.",
  "guardrail_triggered": false,
  "guardrail_reason": null
}
```
