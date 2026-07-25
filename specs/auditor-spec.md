# Layer 3: Audit Logger Specification (`auditor.py`)

## Objective
`auditor.py` records every triage evaluation event to a persistent JSONL log file (`logs/audit.jsonl`).

## Component Contract

### Function Signature
```python
def log_audit_event(
    user_text: str,
    has_image: bool,
    classification_result: dict,
    response_text: str,
    log_path: str = "logs/audit.jsonl"
) -> bool:
```

### Log Schema
Each line in `logs/audit.jsonl` is a valid JSON object:
```json
{
  "timestamp": "2026-07-25T12:54:39Z",
  "user_text_snippet": "First 100 chars of user description",
  "has_image": true,
  "assigned_tier": "GREEN | YELLOW | RED",
  "guardrail_triggered": false,
  "guardrail_reason": null,
  "reasoning_summary": "Brief classifier summary",
  "response_snippet": "First 150 chars of response"
}
```
