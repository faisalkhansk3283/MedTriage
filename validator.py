"""
Layer 0: Input Validator (validator.py)
Pre-processes and validates image and text inputs before passing to Gemini API.
"""

import io

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

def validate_input(image_input, text_description: str) -> dict:
    """
    Validates the input parameters.
    """
    sanitized_text = (text_description or "").strip()
    
    if not sanitized_text and image_input is None:
        return {
            "valid": False,
            "error": "Please provide a text description or upload/generate a symptom image.",
            "processed_image": None,
            "sanitized_text": ""
        }
        
    processed_image = None
    if image_input is not None and HAS_PIL:
        try:
            if isinstance(image_input, Image.Image):
                processed_image = image_input.convert("RGB")
            elif isinstance(image_input, str):  # File path
                processed_image = Image.open(image_input).convert("RGB")
            elif isinstance(image_input, bytes):
                processed_image = Image.open(io.BytesIO(image_input)).convert("RGB")
        except Exception as e:
            return {
                "valid": False,
                "error": f"Failed to process image file: {str(e)}",
                "processed_image": None,
                "sanitized_text": sanitized_text
            }
    elif image_input is not None:
        processed_image = image_input

    return {
        "valid": True,
        "error": None,
        "processed_image": processed_image,
        "sanitized_text": sanitized_text
    }
