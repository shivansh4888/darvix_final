"""
Prompt Engineer Module
Transforms plain scene descriptions into rich, cinematic image generation prompts.
Uses Hugging Face free inference API (FLAN-T5 or fallback to template-based).
"""

import os
import re
import json
import logging
import requests

logger = logging.getLogger(__name__)

HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
HF_API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-large"

STYLES = {
    "cinematic": {
        "label": "🎬 Cinematic",
        "suffix": "cinematic photography, dramatic lighting, film still, 8K, depth of field, anamorphic lens",
        "negative": "cartoon, anime, painting, drawing, blurry, low quality",
        "color_palette": "warm golden hour tones, deep shadows",
    },
    "pixar": {
        "label": "🎨 Pixar/3D",
        "suffix": "Pixar animation style, 3D render, vibrant colors, smooth shading, Disney quality, octane render",
        "negative": "realistic, photographic, dark, gritty, sketch",
        "color_palette": "bright saturated colors, soft ambient light",
    },
    "comic": {
        "label": "💥 Comic Book",
        "suffix": "comic book art, bold ink outlines, halftone dots, superhero style, vibrant flat colors, Marvel/DC style",
        "negative": "photorealistic, blurry, 3d render, watercolor",
        "color_palette": "bold primaries with black ink lines",
    },
    "cyberpunk": {
        "label": "🌆 Cyberpunk",
        "suffix": "cyberpunk aesthetic, neon lights, rain-soaked streets, futuristic city, blade runner style, high contrast",
        "negative": "natural, daylight, pastoral, cartoon",
        "color_palette": "neon magenta, cyan, electric blue on dark backgrounds",
    },
    "anime": {
        "label": "🌸 Anime",
        "suffix": "anime art style, Studio Ghibli inspired, detailed background, soft cel shading, expressive characters",
        "negative": "photorealistic, 3d render, western cartoon",
        "color_palette": "pastel tones with vibrant accents",
    },
    "watercolor": {
        "label": "🖌️ Watercolor",
        "suffix": "watercolor painting, soft washes, artistic brushstrokes, impressionistic, fine art illustration",
        "negative": "photorealistic, 3d, harsh edges, digital art",
        "color_palette": "soft muted washes, bleeding edges",
    },
}

# Cinematic vocabulary for template-based enhancement
CAMERA_ANGLES = ["wide establishing shot", "close-up", "medium shot", "over-the-shoulder shot", "bird's eye view", "low angle shot"]
LIGHTING = ["golden hour light", "dramatic side lighting", "soft diffused light", "harsh contrast", "misty atmospheric light"]
MOOD_WORDS = ["tense", "serene", "mysterious", "euphoric", "melancholic", "triumphant", "ominous", "peaceful"]

# Scene-type detection keywords
SCENE_KEYWORDS = {
    "action": ["run", "fight", "chase", "battle", "attack", "escape", "jump", "crash"],
    "dialogue": ["said", "spoke", "whispered", "shouted", "asked", "replied", "conversation"],
    "environment": ["forest", "city", "ocean", "mountain", "desert", "space", "underground", "sky"],
    "emotional": ["felt", "realized", "understood", "feared", "loved", "hoped", "despaired"],
}


class PromptEngineer:
    """Enhances scene descriptions into rich image generation prompts."""

    def enhance_prompt(
        self,
        scene_text: str,
        style: str = "cinematic",
        character_desc: str = "",
        scene_index: int = 0,
        total_scenes: int = 4,
    ) -> str:
        """
        Build a rich prompt from a scene description.
        Tries LLM enhancement first, falls back to template-based.
        """
        style_config = STYLES.get(style, STYLES["cinematic"])

        # Try LLM enhancement if API token is available
        if HF_API_TOKEN:
            enhanced = self._llm_enhance(scene_text, style)
            if enhanced:
                return self._assemble_prompt(enhanced, character_desc, style_config, scene_index, total_scenes)

        # Template-based enhancement
        return self._template_enhance(scene_text, character_desc, style_config, scene_index, total_scenes)

    def _llm_enhance(self, scene_text: str, style: str) -> str | None:
        """Use FLAN-T5 via HuggingFace free API to enhance the prompt."""
        try:
            instruction = (
                f"Convert this scene description into a detailed, vivid image generation prompt "
                f"in {style} visual style. Focus on visual details, composition, lighting, and mood. "
                f"Be specific and descriptive. Scene: {scene_text}"
            )
            headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
            payload = {
                "inputs": instruction,
                "parameters": {"max_new_tokens": 120, "temperature": 0.7},
            }
            resp = requests.post(HF_API_URL, headers=headers, json=payload, timeout=15)
            if resp.status_code == 200:
                result = resp.json()
                if isinstance(result, list) and result:
                    text = result[0].get("generated_text", "")
                    # Clean up FLAN-T5 output
                    text = text.replace(instruction, "").strip()
                    if len(text) > 20:
                        return text
        except Exception as e:
            logger.warning(f"LLM enhancement failed: {e}")
        return None

    def _template_enhance(
        self,
        scene_text: str,
        character_desc: str,
        style_config: dict,
        scene_index: int,
        total_scenes: int,
    ) -> str:
        """Template-based cinematic prompt enhancement."""
        # Detect scene type
        scene_type = self._detect_scene_type(scene_text)

        # Pick camera and lighting based on scene type and position
        import random
        rng_seed = scene_index + hash(scene_text[:20]) % 100
        random.seed(rng_seed)

        if scene_type == "action":
            camera = random.choice(["dynamic low angle shot", "tracking shot", "extreme close-up"])
            lighting = random.choice(["harsh dramatic lighting", "explosive flash lighting"])
        elif scene_type == "environment":
            camera = random.choice(["wide establishing shot", "panoramic view", "aerial shot"])
            lighting = random.choice(["golden hour light", "atmospheric haze", "dramatic cloudscape"])
        elif scene_type == "dialogue":
            camera = random.choice(["medium two-shot", "over-the-shoulder shot", "close-up on face"])
            lighting = random.choice(["soft diffused light", "warm intimate lighting"])
        elif scene_type == "emotional":
            camera = random.choice(["close-up", "intimate medium shot"])
            lighting = random.choice(["soft side lighting", "window light", "candlelight"])
        else:
            camera = CAMERA_ANGLES[scene_index % len(CAMERA_ANGLES)]
            lighting = LIGHTING[scene_index % len(LIGHTING)]

        mood = MOOD_WORDS[scene_index % len(MOOD_WORDS)]

        # Arc position
        if scene_index == 0:
            arc_note = "establishing scene, world-building"
        elif scene_index == total_scenes - 1:
            arc_note = "climactic moment, emotional resolution"
        else:
            arc_note = "rising tension, story progression"

        # Build prompt
        parts = []
        if character_desc:
            parts.append(f"Character: {character_desc}")
        parts.append(scene_text)
        parts.append(camera)
        parts.append(lighting)
        parts.append(f"{mood} atmosphere")
        parts.append(style_config["color_palette"])
        parts.append(arc_note)
        parts.append(style_config["suffix"])

        return ", ".join(parts)

    def _assemble_prompt(
        self,
        base: str,
        character_desc: str,
        style_config: dict,
        scene_index: int,
        total_scenes: int,
    ) -> str:
        """Assemble final prompt with style suffix."""
        parts = []
        if character_desc:
            parts.append(f"Character: {character_desc}")
        parts.append(base)
        parts.append(style_config["suffix"])
        return ", ".join(parts)

    def _detect_scene_type(self, text: str) -> str:
        """Detect scene type from keywords."""
        text_lower = text.lower()
        scores = {}
        for scene_type, keywords in SCENE_KEYWORDS.items():
            scores[scene_type] = sum(1 for kw in keywords if kw in text_lower)
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "general"

    def get_negative_prompt(self, style: str) -> str:
        return STYLES.get(style, STYLES["cinematic"])["negative"]

    def get_styles(self) -> list[dict]:
        return [{"id": k, "label": v["label"]} for k, v in STYLES.items()]
