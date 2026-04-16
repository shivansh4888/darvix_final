"""
Pitch Visualizer - Main Flask Application
"""

import os
import uuid
import json
import base64
import logging
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from modules.text_processor import TextProcessor
from modules.prompt_engineer import PromptEngineer
from modules.image_generator import ImageGenerator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

# Initialize modules
text_processor = TextProcessor()
prompt_engineer = PromptEngineer()
image_generator = ImageGenerator()

# In-memory storyboard store (use Redis/DB for production)
storyboards = {}


@app.route("/")
def index():
    return send_from_directory("../frontend", "index.html")


@app.route("/api/generate", methods=["POST"])
def generate_storyboard():
    """Generate a full storyboard from narrative text."""
    try:
        data = request.get_json()
        if not data or "text" not in data:
            return jsonify({"error": "No text provided"}), 400

        narrative = data["text"].strip()
        style = data.get("style", "cinematic")
        character_desc = data.get("character_desc", "")

        if len(narrative) < 20:
            return jsonify({"error": "Text too short. Please provide 3–6 sentences."}), 400

        logger.info(f"Generating storyboard for style={style}")

        # Step 1: Split narrative into scenes
        scenes = text_processor.split_into_scenes(narrative)
        logger.info(f"Split into {len(scenes)} scenes")

        # Step 2: Enhance prompts for each scene
        enhanced_prompts = []
        for i, scene in enumerate(scenes):
            prompt = prompt_engineer.enhance_prompt(
                scene_text=scene,
                style=style,
                character_desc=character_desc,
                scene_index=i,
                total_scenes=len(scenes),
            )
            enhanced_prompts.append(prompt)

        # Step 3: Generate images for each scene
        storyboard_id = str(uuid.uuid4())
        panels = []

        for i, (scene, prompt) in enumerate(zip(scenes, enhanced_prompts)):
            logger.info(f"Generating image for scene {i+1}/{len(scenes)}")
            result = image_generator.generate(prompt, style=style, seed=i * 42)

            panel = {
                "id": str(uuid.uuid4()),
                "scene_index": i,
                "caption": scene,
                "enhanced_prompt": prompt,
                "image_data": result.get("image_data"),
                "image_url": result.get("image_url"),
                "error": result.get("error"),
            }
            panels.append(panel)

        storyboard = {
            "id": storyboard_id,
            "narrative": narrative,
            "style": style,
            "character_desc": character_desc,
            "panels": panels,
        }
        storyboards[storyboard_id] = storyboard

        return jsonify({"storyboard_id": storyboard_id, "panels": panels, "scene_count": len(panels)})

    except Exception as e:
        logger.error(f"Error generating storyboard: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/regenerate", methods=["POST"])
def regenerate_panel():
    """Regenerate a single panel without affecting others."""
    try:
        data = request.get_json()
        storyboard_id = data.get("storyboard_id")
        panel_id = data.get("panel_id")
        custom_prompt = data.get("custom_prompt", "")

        if storyboard_id not in storyboards:
            return jsonify({"error": "Storyboard not found"}), 404

        storyboard = storyboards[storyboard_id]
        panel = next((p for p in storyboard["panels"] if p["id"] == panel_id), None)

        if not panel:
            return jsonify({"error": "Panel not found"}), 404

        prompt = custom_prompt if custom_prompt else panel["enhanced_prompt"]
        new_seed = int(uuid.uuid4().int % 10000)
        result = image_generator.generate(prompt, style=storyboard["style"], seed=new_seed)

        panel["image_data"] = result.get("image_data")
        panel["image_url"] = result.get("image_url")
        panel["error"] = result.get("error")
        if custom_prompt:
            panel["enhanced_prompt"] = custom_prompt

        return jsonify({"panel": panel})

    except Exception as e:
        logger.error(f"Error regenerating panel: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/styles", methods=["GET"])
def get_styles():
    """Return available visual styles."""
    return jsonify(prompt_engineer.get_styles())


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "hf_configured": bool(os.getenv("HF_API_TOKEN"))})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
