"""
MedTriage Main Application (app.py)
Gradio UI and pipeline orchestration combining all safety, provider, cost estimation,
and audit layers.
"""

import gradio as gr
import os
import json
from PIL import Image

from config import INSURANCE_PROVIDERS, TIER_GUIDE_PATH, TIER_INFO
from validator import validate_input
from safety import classify_safety_tier
from extractor import extract_symptom_features
from responder import generate_response
from provider_agent import find_nearby_providers
from cost_estimator_agent import estimate_care_cost
from verifier import verify_response_safety
from auditor import log_audit_event, get_recent_audit_logs
from image_generator import generate_demo_image, PRESET_PROMPTS

def run_triage_pipeline(
    uploaded_image,
    generated_image,
    image_source: str,
    text_description: str,
    location: str,
    insurance_provider: str,
    user_api_key: str = ""
):
    """
    Main multi-layer orchestration pipeline.
    """
    if user_api_key.strip():
        os.environ["GEMINI_API_KEY"] = user_api_key.strip()

    # Determine active image based on explicit user selector
    if image_source == "Uploaded File / Camera":
        active_image = uploaded_image
    elif image_source == "In-App Generated Demo Image":
        active_image = generated_image
    else:
        active_image = None  # Text Only

    # Layer 0: Input Validation
    val_result = validate_input(active_image, text_description)
    if not val_result["valid"]:
        error_html = f"<div style='padding: 15px; background-color: #FEF2F2; border: 2px solid #FECACA; border-radius: 8px; color: #991B1B;'>⚠️ <b>Input Error</b>: {val_result['error']}</div>"
        return error_html, "", "", ""

    processed_image = val_result["processed_image"]
    sanitized_text = val_result["sanitized_text"]

    # Layer 1: Safety & Risk Tier Classifier
    classification_result = classify_safety_tier(processed_image, sanitized_text)
    tier = classification_result.get("tier", "YELLOW")

    # Layer 1.5: Symptom Feature Extractor
    symptom_features = extract_symptom_features(sanitized_text, classification_result)

    # Layer 2: Response Generator
    raw_response = generate_response(classification_result, symptom_features, sanitized_text)

    # Layer 2.5: Post-Generation Safety Verifier
    verified_response, _ = verify_response_safety(raw_response, tier)

    # Layer 3A: Provider Finder Agent
    provider_info = find_nearby_providers(location, tier, sanitized_text)

    # Layer 3B: Cost & Insurance Estimator Agent (Itemized Treatment Estimation)
    cost_info = estimate_care_cost(tier, insurance_provider, sanitized_text, symptom_features)

    # Layer 4: Audit Logger
    log_audit_event(
        user_text=sanitized_text,
        has_image=(processed_image is not None),
        classification_result=classification_result,
        response_text=verified_response,
        location=location,
        insurance=insurance_provider
    )

    # Format Triage Status Badge HTML
    tier_meta = TIER_INFO.get(tier, TIER_INFO["YELLOW"])
    badge_html = f"""
    <div style="
        padding: 20px;
        background-color: {tier_meta['bg_color']};
        border: 3px solid {tier_meta['border_color']};
        border-radius: 12px;
        color: {tier_meta['color']};
        font-family: 'Inter', sans-serif;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        margin-bottom: 10px;
    ">
        <h2 style="margin: 0 0 8px 0; font-size: 24px; color: {tier_meta['color']};">{tier_meta['title']}</h2>
        <p style="margin: 0; font-size: 16px; font-weight: 600;">Urgency Rating: {tier_meta['urgency']}</p>
        <p style="margin: 4px 0 0 0; font-size: 14px; opacity: 0.9;">Required Action: {tier_meta['timeframe']}</p>
    </div>
    """

    return (
        badge_html,
        verified_response,
        provider_info["details_markdown"],
        cost_info["details_markdown"]
    )

def handle_image_generation(preset_name: str, custom_prompt: str):
    """Callback for in-app synthetic demo image generator."""
    gen_img = generate_demo_image(preset_name, custom_prompt)
    return gen_img, "In-App Generated Demo Image", f"✅ Demo image generated for: **{preset_name}**. Selected as active image source."

def load_tier_guide():
    if os.path.exists(TIER_GUIDE_PATH):
        with open(TIER_GUIDE_PATH, "r", encoding="utf-8") as f:
            return f.read()
    return "# Tier Guide\nGuide file not found."

def load_audit_logs_markdown():
    logs = get_recent_audit_logs(limit=15)
    if not logs:
        return "*(No audit log events recorded yet.)*"

    md_lines = [
        "| Timestamp | Tier | Guardrail Triggered | User Snippet | Reasoning Summary |",
        "| --- | --- | --- | --- | --- |"
    ]
    for record in logs:
        ts = record.get("timestamp", "")[:19].replace("T", " ")
        tier = record.get("assigned_tier", "UNKNOWN")
        guard = "🚨 YES" if record.get("guardrail_triggered") else "✅ No"
        user_snippet = record.get("user_text_snippet", "").replace("|", "-")
        reasoning = record.get("reasoning_summary", "").replace("|", "-")
        md_lines.append(f"| `{ts}` | **{tier}** | {guard} | {user_snippet} | {reasoning} |")

    return "\n".join(md_lines)

CUSTOM_CSS = """
.container { max-width: 1200px; margin: auto; padding: 20px; }
.main-header { text-align: center; margin-bottom: 20px; }
.main-header h1 { font-size: 2.5rem; color: #1E293B; font-weight: 800; margin-bottom: 5px; }
.main-header p { font-size: 1.1rem; color: #64748B; }
"""

with gr.Blocks(title="MedTriage - AI OTC vs Emergency Health Analyzer", css=CUSTOM_CSS, theme=gr.themes.Soft()) as demo:

    gr.HTML("""
    <div class="main-header">
        <h1>🏥 MedTriage AI</h1>
        <p>Multimodal Medical Risk Classification & Emergency Triage Assistant</p>
    </div>
    """)

    with gr.Row():
        api_key_input = gr.Textbox(
            type="password",
            label="🔑 Gemini API Key (Optional - override env var)",
            placeholder="Paste your Gemini API key (AIzaSy...) here or set $env:GEMINI_API_KEY",
            scale=8
        )

    with gr.Tabs():
        # --- TAB 1: TRIAGE ANALYZER ---
        with gr.TabItem("📋 Symptom Triage Analyzer"):
            with gr.Row():
                # LEFT COLUMN: INPUTS
                with gr.Column(scale=5):
                    gr.Markdown("### 📸 1. Visual Symptom Input Mode")
                    image_source_radio = gr.Radio(
                        choices=["No Image (Text Only)", "Uploaded File / Camera", "In-App Generated Demo Image"],
                        value="No Image (Text Only)",
                        label="Active Image Source for Analysis"
                    )

                    with gr.Tabs():
                        with gr.TabItem("📁 Direct Upload / Camera"):
                            uploaded_img = gr.Image(type="pil", label="Upload Symptom Photo")
                            
                        with gr.TabItem("✨ In-App AI Demo Image Generator"):
                            gr.Markdown("*Generate a synthetic test image for instant demo testing*")
                            preset_dropdown = gr.Dropdown(
                                choices=list(PRESET_PROMPTS.keys()),
                                value="Minor Paper Cut (GREEN)",
                                label="Select Demo Injury Preset"
                            )
                            custom_prompt_input = gr.Textbox(
                                label="Custom Image Prompt (Optional)",
                                placeholder="e.g. close up photo of a small laceration on thumb..."
                            )
                            gen_btn = gr.Button("✨ Generate Synthetic Test Image", variant="secondary")
                            generated_img = gr.Image(type="pil", label="Generated Demo Image Preview", interactive=False)
                            gen_status = gr.Markdown("")

                    gr.Markdown("### 📝 2. Text Context & Navigation Options")
                    text_input = gr.Textbox(
                        lines=3,
                        label="Describe your symptoms / injury",
                        placeholder="e.g., I spilled boiling water over my hand. The skin is bright red with large fluid-filled blisters..."
                    )
                    
                    with gr.Row():
                        location_input = gr.Textbox(
                            label="Your Location (Zip Code / City)",
                            placeholder="e.g. 90210 or San Francisco, CA",
                            value="San Francisco, CA"
                        )
                        insurance_dropdown = gr.Dropdown(
                            choices=INSURANCE_PROVIDERS,
                            value="Private Insurance (BlueCross, Aetna, Cigna, etc.)",
                            label="Insurance Category"
                        )

                    triage_btn = gr.Button("🚨 Analyze & Classify Triage Risk", variant="primary", size="lg")

                # RIGHT COLUMN: OUTPUTS
                with gr.Column(scale=7):
                    gr.Markdown("### 📊 Triage Evaluation Results")
                    status_badge_output = gr.HTML("<div style='padding: 20px; background-color: #F8FAFC; border: 2px dashed #CBD5E1; border-radius: 8px; text-align: center; color: #64748B;'>Submit symptoms to view Triage Classification</div>")
                    
                    with gr.Accordion("🩺 Primary Care & First-Aid Guidance", open=True):
                        guidance_output = gr.Markdown("*(Guidance will appear here after analysis)*")

                    with gr.Accordion("📍 Recommended Nearby Provider Options", open=True):
                        provider_output = gr.Markdown("*(Provider options will appear here)*")

                    with gr.Accordion("💳 Estimated Medical Cost & Insurance Analysis", open=True):
                        cost_output = gr.Markdown("*(Cost estimate will appear here)*")

        # --- TAB 2: TIER GUIDE ---
        with gr.TabItem("📖 Interactive Tier Guide"):
            gr.Markdown(load_tier_guide())

        # --- TAB 3: AUDIT LOG VIEWER ---
        with gr.TabItem("🛡️ Safety Audit Log Viewer"):
            gr.Markdown("### 🛡️ System Audit Trail (`logs/audit.jsonl`)")
            refresh_audit_btn = gr.Button("🔄 Refresh Audit Logs")
            audit_log_display = gr.Markdown(load_audit_logs_markdown())
            refresh_audit_btn.click(fn=load_audit_logs_markdown, outputs=audit_log_display)

    # Event Handlers
    gen_btn.click(
        fn=handle_image_generation,
        inputs=[preset_dropdown, custom_prompt_input],
        outputs=[generated_img, image_source_radio, gen_status]
    )

    triage_btn.click(
        fn=run_triage_pipeline,
        inputs=[
            uploaded_img,
            generated_img,
            image_source_radio,
            text_input,
            location_input,
            insurance_dropdown,
            api_key_input
        ],
        outputs=[
            status_badge_output,
            guidance_output,
            provider_output,
            cost_output
        ]
    )

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860)
