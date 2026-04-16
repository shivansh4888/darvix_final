# 🎬 Pitch Visualizer

**Transform your narrative text into a multi-panel visual storyboard — powered entirely by free AI APIs.**

> A full-stack AI project that converts 3–6 sentences of story text into a cinematic, multi-panel storyboard with scene-split NLP, prompt engineering, and free image generation.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 Smart Scene Splitting | NLP-based (spaCy/NLTK) scene detection with transition word heuristics |
| 🎬 Cinematic Prompt Engine | Template + LLM-based (FLAN-T5) prompt enhancement into vivid visual prompts |
| 🖼 Free Image Generation | Pollinations.ai (no key) → HuggingFace Stable Diffusion → styled SVG fallback |
| 🎭 6 Visual Styles | Cinematic, Pixar 3D, Comic Book, Cyberpunk, Anime, Watercolor |
| 🎬 Story Mode | Animated panel-by-panel story viewer with navigation |
| 🔁 Panel Regeneration | Regenerate any single panel without touching others |
| 🔍 Prompt Inspector | View & edit the enhanced prompt for any panel |
| 📄 PDF Export | Browser-native PDF export of the full storyboard |
| 🖼 Image Download | Download individual panels or all images at once |
| 🎨 Character Engine | Consistent character description injected across all scene prompts |

---

## 🏗 Architecture

```
pitch-visualizer/
├── backend/
│   ├── app.py                    # Flask API server
│   └── modules/
│       ├── text_processor.py     # NLP scene splitting (spaCy/NLTK/regex)
│       ├── prompt_engineer.py    # Prompt enhancement (FLAN-T5 + templates)
│       └── image_generator.py   # Image gen (HF API → Pollinations → SVG)
├── frontend/
│   ├── index.html                # Single-page app
│   ├── css/style.css             # Cinematic dark UI
│   └── js/app.js                 # App logic (fetch, render, export)
├── .env.example                  # Environment variable template
├── Procfile                      # Render.com deployment
├── render.yaml                   # One-click Render deploy config
└── README.md
```

### Image Generation Pipeline

```
User Input
    │
    ▼
TextProcessor.split_into_scenes()    ← spaCy / NLTK / regex fallback
    │
    ▼
PromptEngineer.enhance_prompt()      ← FLAN-T5 (if HF token) OR template engine
    │
    ▼
ImageGenerator.generate()
    ├── 1. HuggingFace Stable Diffusion  (free tier, needs HF_API_TOKEN)
    ├── 2. Pollinations.ai               (free, no token required)
    └── 3. Styled SVG placeholder        (always works)
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- A free [Hugging Face account](https://huggingface.co) (optional but recommended)

### 1. Clone & Install

```bash
git clone https://github.com/yourusername/pitch-visualizer.git
cd pitch-visualizer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your HuggingFace token (optional)
# HF_API_TOKEN=hf_xxxxxxxxxxxx
```

**Where to get a free HF token:**
1. Go to [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Click "New token" → Read access
3. Copy and paste into `.env`

> **Without a token:** The app still works using [Pollinations.ai](https://pollinations.ai) — a completely free, no-auth image generation service.

### 3. Run the App

```bash
cd backend
python app.py
```

Open your browser at **http://localhost:5000**

---

## 📦 Deployment (Free Hosting)

### Render.com (Recommended — Free Tier)

1. Fork this repo to your GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repo
4. Render auto-detects `render.yaml` — just click **Deploy**
5. Add `HF_API_TOKEN` in the Render dashboard → Environment Variables

### Hugging Face Spaces

1. Create a new Space at [huggingface.co/spaces](https://huggingface.co/spaces)
2. Choose "Docker" SDK
3. Upload the project files
4. Add `HF_API_TOKEN` in Space Secrets

---

## 🧪 Example Inputs & Outputs

### Example 1 — Sci-Fi
**Input:**
> "A lone astronaut drifts through the silent void of space, her helmet reflecting distant stars. Suddenly, her radar pulses with an unknown signal from a nearby asteroid. She fires her thrusters and navigates toward it. Inside a crater, she discovers a glowing alien artifact buried in dust. She reaches out her gloved hand and touches it — blinding light erupts around her."

**Style:** Cinematic
**Scenes detected:** 5
**Generated prompts:** *(Cinematic style)*
- Scene 1: `Character: astronaut in silver suit, wide establishing shot, vast black void of space, golden hour light on helmet visor, serene atmosphere...`
- Scene 5: `Climactic moment, blinding light explosion, alien artifact glow, close-up on gloved hand, dramatic contrast lighting...`

---

### Example 2 — Fantasy
**Input:**
> "In a dense enchanted forest, a young wizard discovers a glowing rune carved into an ancient oak. He traces it with trembling fingers and the ground begins to shake. Roots erupt from the earth, forming a doorway to another realm. He steps through and finds himself in a crystal city floating among clouds."

**Style:** Anime

---

### Example 3 — Crime Thriller
**Input:**
> "Detective Maria Chen enters the rain-soaked alley, her flashlight cutting through the fog. She spots a briefcase under the fire escape, chain-locked and unmarked. Her phone buzzes — a blocked number. She answers and hears only breathing, then a whisper: 'Don't open it.'"

**Style:** Cyberpunk

---

## 🛠 Tech Stack

| Layer | Technology | Cost |
|---|---|---|
| Backend | Python + Flask | Free |
| NLP | NLTK + spaCy | Free / Open Source |
| LLM Enhancement | FLAN-T5 via HuggingFace API | Free tier |
| Image Gen (Primary) | Stable Diffusion via HF Inference API | Free tier |
| Image Gen (Fallback) | Pollinations.ai | Completely free |
| Image Gen (Final fallback) | Styled SVG | Always free |
| Frontend | HTML + CSS + Vanilla JS | Free |
| Hosting | Render.com / HF Spaces | Free tier |

**Total cost: $0**

---

## 🎨 Visual Styles

| Style | Description | Best For |
|---|---|---|
| 🎬 Cinematic | Film photography, dramatic lighting | Thrillers, dramas |
| 🎨 Pixar 3D | Animated film, vibrant 3D render | Family, comedy, adventure |
| 💥 Comic Book | Bold ink, halftone, superhero | Action, superhero stories |
| 🌆 Cyberpunk | Neon lights, rain, futuristic | Sci-fi, dystopian |
| 🌸 Anime | Studio Ghibli-inspired, cel shading | Fantasy, romance |
| 🖌️ Watercolor | Artistic washes, impressionistic | Period, literary |

---

## 🔧 Configuration

### Using Local Stable Diffusion (GPU Required)

Uncomment in `requirements.txt`:
```
diffusers==0.29.2
transformers==4.42.4
torch>=2.0.0
accelerate==0.31.0
Pillow==10.3.0
```

Then modify `backend/modules/image_generator.py` to use the local `diffusers` pipeline instead of the API call.

### Using a Different HF Model

In `image_generator.py`, update `HF_MODELS`:
```python
HF_MODELS = [
    "stabilityai/stable-diffusion-xl-base-1.0",  # Better quality
    "stabilityai/stable-diffusion-2-1",
]
```

---

## 📋 API Reference

### `POST /api/generate`
Generate a storyboard from narrative text.

**Request:**
```json
{
  "text": "Your narrative here...",
  "style": "cinematic",
  "character_desc": "tall woman with red hair"
}
```

**Response:**
```json
{
  "storyboard_id": "uuid",
  "scene_count": 5,
  "panels": [
    {
      "id": "panel-uuid",
      "scene_index": 0,
      "caption": "Scene text",
      "enhanced_prompt": "Cinematic prompt...",
      "image_data": "data:image/jpeg;base64,..."
    }
  ]
}
```

### `POST /api/regenerate`
Regenerate a single panel.

**Request:**
```json
{
  "storyboard_id": "uuid",
  "panel_id": "panel-uuid",
  "custom_prompt": "Optional override prompt"
}
```

### `GET /api/styles`
Returns available visual styles.

### `GET /api/health`
Returns server health and HF token status.

---

## 🏆 Why This Stands Out

1. **Zero-Cost Stack** — Works without any paid API. Three-tier image fallback ensures something always renders.
2. **Smart NLP** — Scene splitting uses transition word detection, semantic grouping, and sentence boundary analysis — not naive `.split('.')`.
3. **Prompt Engineering** — Scene-type detection (action/dialogue/environment/emotional) drives different camera angles and lighting choices.
4. **Character Consistency** — Character description is injected into every panel's prompt, maintaining visual continuity.
5. **Story Mode** — Cross-fade animated panel viewer with dot navigation gives a genuine cinematic experience.
6. **Prompt Inspector** — Users can view and manually edit any panel's prompt and regenerate with their custom version.

---
