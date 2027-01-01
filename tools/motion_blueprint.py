"""Motion design contracts; actual animation curves are a later implementation stage."""
from __future__ import annotations

PRIMITIVES = {
    "walk": ["alternating_leg_cycle", "foot_contact", "weight_transfer", "pelvis_sway", "arm_counter_swing"],
    "run": ["flight_phase", "shorter_contact", "forward_lean", "arm_drive"],
    "idle": ["breathing", "micro_sway", "head_micro_motion", "natural_blink"],
    "talk": ["head_gesture", "facial_visemes", "breathing", "eye_attention"],
}

def describe_action(action: str) -> dict:
    if action not in PRIMITIVES:
        raise ValueError(f"Unsupported action: {action}")
    return {"action": action, "requirements": PRIMITIVES[action], "foot_planting_required": action in {"walk", "run"}, "status": "specification_only"}
