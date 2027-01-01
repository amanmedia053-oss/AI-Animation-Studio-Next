"""Scene and camera planning data, independent of rendering."""
from __future__ import annotations

SHOT_TYPES = {"establishing": (24, 35), "wide": (24, 35), "medium": (35, 50), "closeup": (70, 100), "detail": (85, 120)}

def make_scene(location: str, mood: str = "natural") -> dict:
    if not location.strip():
        raise ValueError("Location is required")
    if mood not in {"natural", "dramatic", "warm", "cold", "tense"}:
        raise ValueError("Unsupported mood")
    return {"location": location.strip(), "mood": mood, "lighting": {"key": "motivated_soft", "fill": "controlled", "rim": "subtle"}, "environment": {"geometry": "procedural", "props": [], "materials": "physically_based"}, "status": "planned"}

def make_camera_shot(kind: str) -> dict:
    if kind not in SHOT_TYPES:
        raise ValueError(f"Unsupported shot type: {kind}")
    low, high = SHOT_TYPES[kind]
    return {"type": kind, "focal_length_mm_range": [low, high], "movement": "motivated_smooth", "composition": "subject_aware"}
