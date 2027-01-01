"""Safety contract for validation jobs: never render or create video."""
from pathlib import Path

FORBIDDEN_VALIDATION_OUTPUTS = (".mp4", ".mov", ".mkv", ".avi")


def assert_no_video_outputs(root: Path) -> None:
    found = [str(p) for p in root.rglob("*") if p.is_file() and p.suffix.lower() in FORBIDDEN_VALIDATION_OUTPUTS]
    if found:
        raise AssertionError("Validation must not create video files: " + ", ".join(found))
