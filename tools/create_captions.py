"""Create simple SRT captions from timed segments; no media rendering."""
from __future__ import annotations
from pathlib import Path

def _stamp(seconds: float) -> str:
    if seconds < 0:
        raise ValueError("Caption time cannot be negative")
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_srt(segments: list[dict], destination: Path) -> None:
    rows = []
    previous_end = 0.0
    for i, seg in enumerate(segments, 1):
        start, end, text = float(seg["start"]), float(seg["end"]), str(seg["text"]).strip()
        if not text or start < previous_end or end <= start:
            raise ValueError("Caption segments must be non-empty, ordered and have positive duration")
        rows.extend([str(i), f"{_stamp(start)} --> {_stamp(end)}", text, ""])
        previous_end = end
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(rows), encoding="utf-8")
