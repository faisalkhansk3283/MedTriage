"""
In-App AI Demo Image Generator (image_generator.py)
Generates synthetic medical demo images for testing using Gemini Imagen API
or intelligent prompt-driven procedural rendering.
"""

import os
import re

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    from google import genai
    from google.genai import types
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

from config import GEMINI_API_KEY, IMAGE_GEN_MODEL

PRESET_PROMPTS = {
    "Minor Paper Cut (GREEN)": "A close up photo of a small superficial paper cut on a human fingertip with mild surface redness, clear studio lighting.",
    "Deep Forearm Laceration (YELLOW)": "A detailed medical photo of a deep cut laceration on an arm needing stitches, clean clinical macro shot.",
    "Severe Hand Burn (RED)": "A detailed medical education photo of a severe second-degree skin burn with fluid blisters on a hand, clinical demonstration, high detail.",
    "Spreading Skin Rash (YELLOW)": "A detailed close-up photo of a red patchy localized skin rash on an inner arm, clear medical photography."
}

def generate_demo_image(preset_name: str, custom_prompt: str = ""):
    """
    Generates a demo image based on custom prompt or selected preset.
    """
    raw_prompt = custom_prompt.strip()
    if not raw_prompt and preset_name in PRESET_PROMPTS:
        raw_prompt = PRESET_PROMPTS[preset_name]
    if not raw_prompt:
        raw_prompt = "A close up medical education photo of a minor cut on a finger tip."

    # Format safe medical prompt for Imagen API
    api_prompt = f"A clean medical education macro photograph showing: {raw_prompt}. Realistic lighting, clinical demonstration."

    api_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY)
    
    if api_key and HAS_GENAI and HAS_PIL:
        try:
            client = genai.Client(api_key=api_key)
            result = client.models.generate_images(
                model=IMAGE_GEN_MODEL,
                prompt=api_prompt,
                config=types.GenerateImagesConfig(
                    number_of_images=1,
                    aspect_ratio="1:1"
                )
            )
            if result.generated_images:
                generated = result.generated_images[0]
                import io
                return Image.open(io.BytesIO(generated.image.image_bytes)).convert("RGB")
        except Exception as e:
            print(f"[image_generator.py] Imagen API call: {e}. Falling back to prompt-driven renderer.")

    if HAS_PIL:
        return _generate_realistic_demo_image(preset_name, raw_prompt)
    return None

def _generate_realistic_demo_image(preset_name: str, active_prompt: str):
    """Generates realistic synthetic demonstration images parsing the custom prompt."""
    width, height = 500, 500
    img = Image.new("RGB", (width, height), color=(235, 238, 242))
    draw = ImageDraw.Draw(img)

    # Base realistic skin tone gradient
    for y in range(80, 420):
        r = int(235 - (y - 80) * 0.05)
        g = int(185 - (y - 80) * 0.08)
        b = int(165 - (y - 80) * 0.08)
        draw.line([(80, y), (420, y)], fill=(r, g, b))

    lower_prompt = active_prompt.lower()

    # Parse length / size in prompt (e.g., "3 cm", "3cm", "2 inch")
    cm_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:cm|centimeter|inch)", lower_prompt)
    size_cm = float(cm_match.group(1)) if cm_match else 2.0
    line_len = int(min(max(size_cm * 40, 40), 260))

    if "burn" in lower_prompt or "blister" in lower_prompt:
        # Render blister burn
        radius = int(min(max(size_cm * 30, 40), 120))
        draw.ellipse([250 - radius, 250 - radius, 250 + radius, 250 + radius], fill=(215, 65, 65), outline=(175, 35, 35), width=4)
        draw.ellipse([250 - int(radius*0.6), 250 - int(radius*0.6), 250 + int(radius*0.6), 250 + int(radius*0.6)], fill=(245, 220, 140), outline=(200, 160, 70), width=2)
    elif "rash" in lower_prompt:
        # Render rash
        for dx in range(-60, 70, 20):
            for dy in range(-60, 70, 20):
                cx, cy = 250 + dx, 250 + dy
                draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(225, 75, 75), outline=(200, 50, 50))
    else:
        # Render cut / laceration matching prompt length
        x_start = 250 - (line_len // 2)
        x_end = 250 + (line_len // 2)
        y_center = 250

        # Erythema halo
        draw.ellipse([x_start - 10, y_center - 15, x_end + 10, y_center + 15], outline=(230, 130, 130), width=3)
        # Wound gap
        draw.line([(x_start, y_center), (x_end, y_center)], fill=(120, 10, 10), width=8)
        draw.line([(x_start + 2, y_center), (x_end - 2, y_center)], fill=(180, 30, 30), width=4)

    # Render header banner with user prompt & specifications
    draw.rectangle([10, 10, 490, 60], fill=(30, 41, 59))
    prompt_snippet = active_prompt[:45] + "..." if len(active_prompt) > 45 else active_prompt
    draw.text((20, 22), f"DEMO IMAGE: {prompt_snippet.upper()}", fill=(255, 255, 255))
    draw.text((20, 40), f"Rendered Specification: {size_cm} cm lesion", fill=(148, 163, 184))

    return img
