"""Turn a short story brief into a deterministic, reviewable shot plan."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

def plan_story(brief: str, seconds_per_beat: float = 5.0) -> dict[str, Any]:
    text = " ".join(brief.split())
    if not text:
        raise ValueError("Story brief cannot be empty")
    if seconds_per_beat <= 0:
        raise ValueError("seconds_per_beat must be positive")
    chunks = [x.strip() for x in text.replace("؟", ".").replace("!", ".").split(".") if x.strip()]
    beats = []
    for i, chunk in enumerate(chunks):
        beats.append({
            "id": f"beat_{i+1:03d}", "description": chunk,
            "start_seconds": round(i * seconds_per_beat, 3),
            "end_seconds": round((i + 1) * seconds_per_beat, 3),
            "shot": {"type": "wide" if i == 0 else "medium", "camera_move": "slow_dolly"},
            "environment_tags": ["interior"] if any(w in chunk.lower() for w in ("room", "house", "کور", "کوټه")) else ["general"],
            "status": "planned"
        })
    return {"schema_version": 1, "brief": text, "beats": beats, "duration_seconds": len(beats)*seconds_per_beat, "ready_to_render": False}

def write_plan(brief: str, destination: Path) -> dict[str, Any]:
    result = plan_story(brief)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result
