"""Machine-readable humanoid character requirements; not a finished photoreal model."""
from __future__ import annotations

def make_blueprint(name: str, age_group: str = "adult") -> dict:
    if not name.strip():
        raise ValueError("Character name is required")
    if age_group not in {"adult", "child"}:
        raise ValueError("age_group must be adult or child")
    return {
        "schema_version": 1, "name": name.strip(), "age_group": age_group,
        "proportions": {"height_units": 7.5 if age_group == "adult" else 5.5, "hands": "five_digits_each", "feet": "anatomical"},
        "body_systems": ["torso", "pelvis", "shoulders", "arms", "hands", "legs", "feet", "neck", "head"],
        "face_controls": ["jaw_open", "blink_left", "blink_right", "brow_raise", "smile"],
        "rig_requirements": ["root", "pelvis", "spine", "chest", "neck", "head", "clavicles", "arms", "hands", "legs", "feet"],
        "quality_gates": ["manifold_mesh", "symmetry_review", "skin_weights", "joint_deformation", "facial_review"],
        "status": "specification_only"
    }
