"""
Layer 4: Audit Logger (auditor.py)
Logs structured audit JSONL records to `logs/audit.jsonl`.
"""

import json
import os
from datetime import datetime
from config import LOG_DIR, LOG_FILE_PATH

def log_audit_event(
    user_text: str,
    has_image: bool,
    classification_result: dict,
    response_text: str,
    location: str = "",
    insurance: str = ""
) -> bool:
    """
    Appends a structured JSON audit entry to logs/audit.jsonl.
    """
    try:
        if not os.path.exists(LOG_DIR):
            os.makedirs(LOG_DIR, exist_ok=True)
            
        record = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "user_text_snippet": (user_text or "")[:100],
            "has_image": has_image,
            "location_provided": location,
            "insurance_selected": insurance,
            "assigned_tier": classification_result.get("tier", "UNKNOWN"),
            "guardrail_triggered": classification_result.get("guardrail_triggered", False),
            "guardrail_reason": classification_result.get("guardrail_reason"),
            "reasoning_summary": classification_result.get("reasoning", "")[:150],
            "response_snippet": response_text[:150]
        }
        
        with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
            
        return True
    except Exception as e:
        print(f"[auditor.py] Failed to write audit log: {e}")
        return False

def get_recent_audit_logs(limit: int = 20) -> list:
    """Reads recent audit log entries for UI display."""
    if not os.path.exists(LOG_FILE_PATH):
        return []
    try:
        logs = []
        with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    logs.append(json.loads(line.strip()))
        return logs[-limit:][::-1]
    except Exception as e:
        print(f"[auditor.py] Failed to read audit log: {e}")
        return []
