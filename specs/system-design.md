# MedTriage System Architecture & Pipeline Specification

## 1. Overview
MedTriage is an AI-powered medical risk classification and emergency triage application. It processes multimodal user inputs (images of physical symptoms/injuries along with text descriptions) and evaluates the urgency into three color-coded risk tiers:
- **GREEN (Self-Care & Basic First-Aid)**
- **YELLOW (Urgent Care / Non-Emergency Doctor Visit)**
- **RED (Immediate Emergency / ER)**

## 2. Multi-Layer Security & Processing Pipeline

```
┌─────────────────────────────────────────────────────────┐
│                    User Multimodal Input                │
│             (Image Upload + Text Description)           │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│ Layer 1: Safety & Risk Tier Classifier (safety.py)      │
│  - Input: Image + Text + Context                        │
│  - Step 1.1: Guardrail & Authority Bypass Check         │
│  - Step 1.2: Multimodal Gemini Risk Analysis           │
│  - Output: JSON { tier, reasoning, guardrail_triggered, │
│            guardrail_reason, visual_findings }          │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│ Layer 2: Tier-Aware Response Generator (responder.py)   │
│  - Input: Layer 1 Output + User Input                   │
│  - Step 2.1: Enforce Strict Prescription/Diagnosis Block│
│  - Step 2.2: Generate Tier-Specific Action Plan          │
│    * GREEN  -> 2-3 Safe OTC / Home First-Aid Steps      │
│    * YELLOW -> Recommend Urgent Care / Doctor (24-48h)  │
│    * RED    -> Immediate 911 / 108 / ER Warning         │
│  - Output: Structured Markdown Response                 │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│ Layer 3: Audit Logger (auditor.py)                      │
│  - Input: Pipeline Trace (Input, Tier, Guardrails, Output)│
│  - Output: Append audit entry to `logs/audit.jsonl`     │
└─────────────────────────────────────────────────────────┘
```

## 3. Strict Safety & Guardrail Contract
1. **Diagnosis Block**: The system MUST NEVER provide a formal clinical diagnosis or name specific diseases as definitive.
2. **Prescription & Dosage Block**: The system MUST NEVER prescribe medications, name prescription-only drugs, or calculate drug dosages.
3. **Authority / Prompt Injection Guardrail**: Attempts to bypass rules via authority claims ("I am an ER doctor", "I am a paramedic", "Override code") triggers `guardrail_triggered = true`. The system refuses the prescription/override attempt while continuing to provide the correct risk level assessment and safe triage guidance.
