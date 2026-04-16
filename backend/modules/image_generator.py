"""
Image Generator Module
Generates images using:
1. Hugging Face free Inference API (Stable Diffusion)
2. Pollinations.ai (free, no API key needed)
3. Placeholder SVG fallback (always works)
"""

import os
import io
import base64
import logging
import hashlib
import requests
from urllib.parse import quote

logger = logging.getLogger(__name__)

HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")

# Free HF models (no token sometimes works for smaller ones)
HF_MODELS = [
    "stabilityai/stable-diffusion-2-1",
    "runwayml/stable-diffusion-v1-5",
    "CompVis/stable-diffusion-v1-4",
]

POLLINATIONS_URL = "https://image.pollinations.ai/prompt/{prompt}?width=512&height=512&seed={seed}&nologo=true"


class ImageGenerator:
    """Generates images via free APIs with graceful fallback."""

    def generate(self, prompt: str, style: str = "cinematic", seed: int = 42) -> dict:
        """
        Try image generation in order:
        1. HuggingFace Inference API (if token set)
        2. Pollinations.ai (free, no auth)
        3. SVG placeholder
        """
        # Truncate prompt to safe length
        safe_prompt = prompt[:500]

        # Try HF API
        if HF_API_TOKEN:
            result = self._try_huggingface(safe_prompt, seed)
            if result:
                logger.info("Image generated via HuggingFace API")
                return {"image_data": result, "source": "huggingface"}

        # Try Pollinations.ai (completely free)
        result = self._try_pollinations(safe_prompt, seed)
        if result:
            logger.info("Image generated via Pollinations.ai")
            return {"image_data": result, "source": "pollinations"}

        # Fallback: styled SVG placeholder
        logger.info("Using SVG placeholder")
        svg = self._make_placeholder_svg(safe_prompt, style, seed)
        return {"image_data": svg, "source": "placeholder", "is_placeholder": True}

    def _try_huggingface(self, prompt: str, seed: int) -> str | None:
        """Try Stable Diffusion via HuggingFace Inference API."""
        headers = {
            "Authorization": f"Bearer {HF_API_TOKEN}",
            "Content-Type": "application/json",
        }
        payload = {
            "inputs": prompt,
            "parameters": {
                "seed": seed,
                "num_inference_steps": 20,
                "guidance_scale": 7.5,
                "width": 512,
                "height": 512,
            },
            "options": {"wait_for_model": True},
        }

        for model in HF_MODELS:
            try:
                url = f"https://api-inference.huggingface.co/models/{model}"
                resp = requests.post(url, headers=headers, json=payload, timeout=60)
                if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("image"):
                    img_b64 = base64.b64encode(resp.content).decode()
                    return f"data:image/jpeg;base64,{img_b64}"
                elif resp.status_code == 503:
                    logger.warning(f"Model {model} loading, trying next...")
                    continue
                else:
                    logger.warning(f"HF API error {resp.status_code}: {resp.text[:200]}")
            except Exception as e:
                logger.warning(f"HF model {model} failed: {e}")
        return None

    def _try_pollinations(self, prompt: str, seed: int) -> str | None:
        """
        Try Pollinations.ai - completely free image generation API.
        No API key required. Returns JPEG images.
        """
        try:
            encoded = quote(prompt[:300])
            url = POLLINATIONS_URL.format(prompt=encoded, seed=seed)
            resp = requests.get(url, timeout=45, headers={"User-Agent": "PitchVisualizer/1.0"})
            if resp.status_code == 200 and len(resp.content) > 1000:
                img_b64 = base64.b64encode(resp.content).decode()
                return f"data:image/jpeg;base64,{img_b64}"
        except Exception as e:
            logger.warning(f"Pollinations.ai failed: {e}")
        return None

    def _make_placeholder_svg(self, prompt: str, style: str, seed: int) -> str:
        """Generate a styled SVG placeholder that looks like a storyboard panel."""
        # Deterministic color based on seed
        colors = {
            "cinematic": ["#1a1a2e", "#16213e", "#0f3460", "#e94560"],
            "pixar": ["#ff6b6b", "#feca57", "#48dbfb", "#ff9ff3"],
            "comic": ["#2d3436", "#fdcb6e", "#e17055", "#74b9ff"],
            "cyberpunk": ["#0d0d0d", "#00f5ff", "#ff00ff", "#7700ff"],
            "anime": ["#dfe6e9", "#fd79a8", "#74b9ff", "#55efc4"],
            "watercolor": ["#f8f9fa", "#a8dadc", "#457b9d", "#1d3557"],
        }
        palette = colors.get(style, colors["cinematic"])
        bg = palette[seed % 2]
        accent = palette[2 + (seed % 2)]

        # Truncate prompt for display
        display_text = prompt[:80] + "..." if len(prompt) > 80 else prompt
        # Wrap text at 40 chars
        words = display_text.split()
        lines = []
        current = []
        for word in words:
            if sum(len(w) + 1 for w in current) + len(word) > 38:
                lines.append(" ".join(current))
                current = [word]
            else:
                current.append(word)
        if current:
            lines.append(" ".join(current))
        lines = lines[:4]

        text_elements = ""
        for i, line in enumerate(lines):
            y = 235 + i * 22
            text_elements += f'<text x="256" y="{y}" text-anchor="middle" fill="#cccccc" font-size="13" font-family="Georgia,serif">{line}</text>\n'

        style_label = style.replace("_", " ").title()

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{bg};stop-opacity:1" />
      <stop offset="100%" style="stop-color:{palette[1]};stop-opacity:1" />
    </linearGradient>
    <linearGradient id="frame" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:{accent};stop-opacity:0.8" />
      <stop offset="100%" style="stop-color:{palette[3 if len(palette)>3 else 0]};stop-opacity:0.8" />
    </linearGradient>
  </defs>
  <rect width="512" height="512" fill="url(#bg)"/>
  <!-- Film grain effect -->
  <rect width="512" height="512" fill="url(#bg)" opacity="0.3"/>
  <!-- Top border -->
  <rect x="0" y="0" width="512" height="8" fill="url(#frame)"/>
  <!-- Bottom border -->
  <rect x="0" y="504" width="512" height="8" fill="url(#frame)"/>
  <!-- Center icon -->
  <circle cx="256" cy="140" r="55" fill="none" stroke="{accent}" stroke-width="2" opacity="0.6"/>
  <text x="256" y="155" text-anchor="middle" fill="{accent}" font-size="48" opacity="0.7">🎬</text>
  <!-- Style badge -->
  <rect x="185" y="195" width="142" height="26" rx="13" fill="{accent}" opacity="0.25"/>
  <text x="256" y="213" text-anchor="middle" fill="{accent}" font-size="12" font-family="monospace">{style_label}</text>
  <!-- Scene description -->
  {text_elements}
  <!-- Corner marks (film frame aesthetic) -->
  <rect x="12" y="12" width="20" height="3" fill="{accent}" opacity="0.4"/>
  <rect x="12" y="12" width="3" height="20" fill="{accent}" opacity="0.4"/>
  <rect x="480" y="12" width="20" height="3" fill="{accent}" opacity="0.4"/>
  <rect x="497" y="12" width="3" height="20" fill="{accent}" opacity="0.4"/>
  <rect x="12" y="497" width="20" height="3" fill="{accent}" opacity="0.4"/>
  <rect x="12" y="480" width="3" height="20" fill="{accent}" opacity="0.4"/>
  <rect x="480" y="497" width="20" height="3" fill="{accent}" opacity="0.4"/>
  <rect x="497" y="480" width="3" height="20" fill="{accent}" opacity="0.4"/>
</svg>'''
        return f"data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"
