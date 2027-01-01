from pathlib import Path
import pytest
from tools.create_captions import write_srt

def test_srt_writer_preserves_unicode(tmp_path: Path):
    out = tmp_path / "captions.srt"
    write_srt([{"start": 0, "end": 1.25, "text": "سلام نړۍ"}], out)
    data = out.read_text(encoding="utf-8")
    assert "سلام نړۍ" in data
    assert "00:00:00,000 --> 00:00:01,250" in data

def test_srt_rejects_overlapping_segments(tmp_path: Path):
    with pytest.raises(ValueError):
        write_srt([{"start": 0, "end": 2, "text": "A"}, {"start": 1, "end": 3, "text": "B"}], tmp_path / "x.srt")
