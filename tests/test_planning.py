import pytest
from tools.story_planner import plan_story
from tools.character_blueprint import make_blueprint
from tools.motion_blueprint import describe_action
from tools.scene_blueprint import make_scene, make_camera_shot
from tools.audio_blueprint import make_audio_plan

def test_story_splits_sentences_and_is_not_render_ready():
    p = plan_story("A traveler enters. He looks around.")
    assert len(p["beats"]) == 2
    assert p["ready_to_render"] is False

def test_story_rejects_empty_and_invalid_duration():
    with pytest.raises(ValueError): plan_story(" ")
    with pytest.raises(ValueError): plan_story("Hello", 0)

def test_character_blueprint_contract():
    b = make_blueprint("Traveler")
    assert "hands" in b["body_systems"]
    assert b["status"] == "specification_only"

def test_motion_requires_grounded_walk():
    assert describe_action("walk")["foot_planting_required"] is True

def test_scene_and_camera_validation():
    assert make_scene("Mountain valley")["status"] == "planned"
    assert make_camera_shot("closeup")["focal_length_mm_range"] == [70, 100]
    with pytest.raises(ValueError): make_camera_shot("unknown")

def test_audio_plan_supports_pashto():
    assert make_audio_plan("ps", "سلام")["lip_sync"]["viseme_track_required"]
