# Cost & Insurance Estimator Agent Specification (`cost_estimator_agent.py`)

## Objective
The `cost_estimator_agent` module analyzes estimated out-of-pocket costs based on facility type (Urgent Care vs ER) and the user's insurance status, reducing financial anxiety while encouraging necessary medical care.

## Component Contract

### Function Signature
```python
def estimate_care_cost(tier: str, insurance_status: str) -> dict:
```

### Cost Estimation Logic Matrix

#### 1. Urgent Care (YELLOW Tier)
- **Private Insurance (BCBS, Aetna, Cigna, etc.)**:
  - Estimated Copay: **$20 – $75**
  - Notes: Coverage depends on in-network status.
- **Medicaid / Medicare**:
  - Estimated Copay: **$0 – $15**
- **Uninsured / Self-Pay**:
  - Estimated Cost: **$120 – $250**
  - Financial Advice: Inquire about self-pay prompt payment discounts or sliding-scale community health centers (FQHCs).

#### 2. Emergency Room (RED Tier)
- **Private Insurance**:
  - Estimated ER Copay: **$250 – $500+** (deductible applies).
- **Medicaid / Medicare**:
  - Estimated Copay: **$0 – $50**
- **Uninsured / Self-Pay**:
  - Estimated Cost: **$500 – $2,000+**
  - 🛡️ **Crucial Legal Rights Notice (EMTALA)**: Federal law requires Emergency Rooms to evaluate and stabilize emergency medical conditions regardless of insurance or ability to pay. Hospital Charity Care & Financial Assistance programs are available by law.

### Output Schema
```json
{
  "estimated_range": "$20 - $75",
  "payment_category": "Private Insurance Copay | Self-Pay Range",
  "cost_breakdown": "Explanation of copay, deductible, or self-pay discount context.",
  "financial_assistance_note": "Charity care or sliding scale info if applicable.",
  "disclaimer": "Estimates are for informational purposes only. Do not delay emergency care."
}
```
