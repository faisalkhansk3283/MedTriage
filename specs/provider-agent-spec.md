# Provider Finder Agent Specification (`provider_agent.py`)

## Objective
The `provider_agent` module is activated when MedTriage evaluates a symptom as **YELLOW** or **RED**. It uses location context (Zip code or City) and the assigned risk tier to recommend the appropriate healthcare facility type.

## Component Contract

### Function Signature
```python
def find_nearby_providers(location: str, tier: str, symptom_type: str) -> dict:
```

### Facility Mapping Logic

#### 1. YELLOW Tier (Urgent / 24–48h Visit)
- **Target Facilities**:
  - Urgent Care Centers
  - Retail Walk-in Clinics (e.g., CVS MinuteClinic, Walgreens Healthcare Clinic)
  - Telehealth Urgent Care services
- **Guidance Provided**: Expected wait times (typically 15–45 min), opening hours context, search link for local urgent care centers.

#### 2. RED Tier (Immediate Emergency)
- **Target Facilities**:
  - Hospital Emergency Rooms (ER)
  - Level 1 / Level 2 Trauma Centers
- **Guidance Provided**:
  - 🚨 **Primary Warning**: Call 911 / 108 immediately if unable to transport safely.
  - Nearest hospital ER search query and navigation context.

### Output Schema
```json
{
  "facility_type": "Urgent Care | Hospital Emergency Room",
  "recommended_action": "Visit nearest Urgent Care within 24-48h | Proceed to nearest ER immediately",
  "search_query": "Urgent care clinics near [Location]",
  "facility_notes": "Urgent Care is suitable for non-life-threatening deep cuts, sprains, or moderate rashes."
}
```
