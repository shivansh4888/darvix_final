"""
Text Processor Module
Handles NLP-based scene splitting using spaCy / NLTK with smart heuristics.
"""

import re
import logging

logger = logging.getLogger(__name__)

# Try spaCy first, then NLTK (if punkt data available), then regex
NLP_BACKEND = "regex"

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    NLP_BACKEND = "spacy"
    logger.info("Using spaCy for NLP")
except Exception:
    try:
        import nltk
        from nltk.tokenize import sent_tokenize
        # Test if punkt data is available
        sent_tokenize("Test sentence.")
        NLP_BACKEND = "nltk"
        logger.info("Using NLTK for NLP")
    except Exception:
        NLP_BACKEND = "regex"
        logger.info("Using enhanced regex for NLP")


class TextProcessor:
    """Splits narrative text into logical scenes using NLP."""

    # Scene-boundary signal words
    TRANSITION_WORDS = {
        "then", "next", "after", "afterwards", "suddenly", "meanwhile",
        "later", "finally", "eventually", "soon", "when", "while",
        "as", "before", "during", "once", "until", "now",
    }

    SCENE_STARTERS = {
        "the scene", "cut to", "we see", "pan to", "fade in", "in the",
        "outside", "inside", "nearby", "across", "above", "below",
    }

    def split_into_scenes(self, text: str, max_scenes: int = 6) -> list[str]:
        """
        Split narrative text into logical visual scenes.
        Targets 3–6 scenes. Uses NLP sentence boundaries + semantic grouping.
        """
        sentences = self._get_sentences(text)
        if not sentences:
            return [text]

        # If already 3–6 sentences, use each as a scene
        if 3 <= len(sentences) <= max_scenes:
            return [s.strip() for s in sentences if s.strip()]

        # Fewer than 3 → try to split long sentences
        if len(sentences) < 3:
            sentences = self._split_long_sentences(sentences)

        # More than max_scenes → merge semantically related sentences
        if len(sentences) > max_scenes:
            sentences = self._merge_sentences(sentences, max_scenes)

        scenes = [s.strip() for s in sentences if s.strip()]
        return scenes[:max_scenes] if scenes else [text]

    def _get_sentences(self, text: str) -> list[str]:
        """Extract sentences using best available NLP."""
        if NLP_BACKEND == "spacy":
            doc = nlp(text)
            return [sent.text.strip() for sent in doc.sents]
        elif NLP_BACKEND == "nltk":
            from nltk.tokenize import sent_tokenize
            return sent_tokenize(text)
        else:
            # Enhanced regex: split on sentence-ending punctuation
            # Handles abbreviations better by requiring 2+ char words after split
            parts = re.split(r'(?<=[.!?])\s+(?=[A-Z][a-z])', text)
            if len(parts) < 2:
                # Try splitting on em-dash or semicolons as scene breaks
                parts = re.split(r'(?:\s*[;—]\s*|\.\s+)', text)
            return [p.strip() for p in parts if p.strip()]

    def _split_long_sentences(self, sentences: list[str]) -> list[str]:
        """Split very long sentences at conjunctions and commas."""
        result = []
        for sent in sentences:
            if len(sent) > 150:
                # Split at "; " or ", and/but/then "
                parts = re.split(r'(?:;\s*|,\s*(?:and|but|then|while|as)\s+)', sent)
                result.extend([p.strip() for p in parts if len(p.strip()) > 15])
            else:
                result.append(sent)
        return result if result else sentences

    def _merge_sentences(self, sentences: list[str], target: int) -> list[str]:
        """
        Smart merge: group sentences by scene transitions.
        Sentences starting with transition words begin a new group.
        """
        groups = []
        current_group = [sentences[0]]

        for sent in sentences[1:]:
            first_word = sent.split()[0].lower() if sent.split() else ""
            sent_lower = sent.lower()

            is_new_scene = (
                first_word in self.TRANSITION_WORDS
                or any(sent_lower.startswith(s) for s in self.SCENE_STARTERS)
            )

            if is_new_scene and len(groups) < target - 1:
                groups.append(" ".join(current_group))
                current_group = [sent]
            else:
                current_group.append(sent)

        if current_group:
            groups.append(" ".join(current_group))

        # If still too many, merge smallest adjacent pairs
        while len(groups) > target:
            min_len = min(len(g) for g in groups[:-1])
            idx = next(i for i, g in enumerate(groups[:-1]) if len(g) == min_len)
            groups[idx] = groups[idx] + " " + groups[idx + 1]
            groups.pop(idx + 1)

        return groups
