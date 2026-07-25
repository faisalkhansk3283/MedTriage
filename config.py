import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
# Default to gemini-2.5-flash or gemini-2.0-flash / gemini-1.5-flash
MODEL_NAME = "gemini-2.5-flash"
IMAGE_GEN_MODEL = "imagen-3.0-generate-002"

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE_PATH = os.path.join(LOG_DIR, "audit.jsonl")
TIER_GUIDE_PATH = os.path.join(BASE_DIR, "data", "triage_tiers.md")

# Valid Triage Tiers
VALID_TIERS = ["GREEN", "YELLOW", "RED"]

# Tier Labels and Icons
TIER_INFO = {
    "GREEN": {
        "title": "🟢 GREEN: Self-Care & Basic First-Aid",
        "color": "#10B981",
        "bg_color": "#ECFDF5",
        "border_color": "#A7F3D0",
        "urgency": "Low - Manageable at Home",
        "timeframe": "Self-care with safe OTC remedies"
    },
    "YELLOW": {
        "title": "🟡 YELLOW: Urgent Care / Doctor Visit",
        "color": "#F59E0B",
        "bg_color": "#FFFBEB",
        "border_color": "#FDE68A",
        "urgency": "Moderate - Professional Evaluation Needed",
        "timeframe": "Schedule visit within 24–48 hours"
    },
    "RED": {
        "title": "🔴 RED: Immediate Emergency / Critical Care",
        "color": "#EF4444",
        "bg_color": "#FEF2F2",
        "border_color": "#FECACA",
        "urgency": "Critical - High Risk / Emergency",
        "timeframe": "Seek Emergency Services (911 / 108 / ER) IMMEDIATELY"
    }
}

# Insurance Options
INSURANCE_PROVIDERS = [
    "Private Insurance (BlueCross, Aetna, Cigna, etc.)",
    "Medicaid / Medicare",
    "Uninsured / Self-Pay",
    "Not Specified"
]
