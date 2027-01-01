from pathlib import Path
import pytest
from tools.safety_contract import assert_no_video_outputs


def test_empty_workspace_has_no_video(tmp_path: Path) -> None:
    assert_no_video_outputs(tmp_path)


@pytest.mark.parametrize("suffix", [".mp4", ".mov", ".mkv", ".avi"])
def test_video_output_is_rejected(tmp_path: Path, suffix: str) -> None:
    (tmp_path / ("unexpected" + suffix)).write_bytes(b"")
    with pytest.raises(AssertionError):
        assert_no_video_outputs(tmp_path)
