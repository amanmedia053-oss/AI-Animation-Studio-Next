"""Audio planning contract; no speech synthesis is invoked during validation."""
from __future__ import annotations

SUPPORTED_LANGUAGES = {"ps": "Pashto", "fa": "Dari", "en": "English"}

def make_audio_plan(language: str, narration_text: str) -> dict:
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("language must be ps, fa, or en")
    if not narration_text.strip():
        raise ValueError("Narration text is required")
    return {"language": language, "language_name": SUPPORTED_LANGUAGES[language], "text": narration_text.strip(), "voice_style": "natural_conversational", "timing": "align_to_sentence_and_word_boundaries", "lip_sync": {"method": "phoneme_to_viseme", "viseme_track_required": True}, "status": "planned"}
