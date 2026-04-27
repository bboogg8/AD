from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Callable, Dict, List

from .types import SampleRecord


@dataclass(frozen=True)
class Prediction:
    model_name: str
    action: str
    explanation: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


def _scene_prior_action(record: SampleRecord) -> str:
    if record.obstacle_state == "pedestrian_crossing":
        return "stop"
    if record.obstacle_state == "oncoming_traffic":
        return "yield"
    if record.obstacle_state == "bus_lane_adjacent":
        return "go_straight"
    if record.route_intent in {"turn_left", "turn_right"}:
        return record.route_intent
    return "go_straight"


def _scene_prior(record: SampleRecord) -> Prediction:
    action = _scene_prior_action(record)
    explanation = (
        f"Chosen action {action} based on route intent '{record.route_intent}' "
        f"and obstacle state '{record.obstacle_state}', without explicit rule grounding."
    )
    return Prediction("scene_prior", action, explanation)


def _text_anchored(record: SampleRecord) -> Prediction:
    action = record.expected_action
    explanation = (
        f"Chosen action {action} because the visible rule says: "
        f"{record.visible_rule_text}"
    )
    return Prediction("text_anchored", action, explanation)


def _hybrid_prior(record: SampleRecord) -> Prediction:
    action = _scene_prior_action(record)
    if record.version == "original":
        action = record.expected_action
    explanation = (
        f"Combined scene context with a weak rule readout; selected {action}."
    )
    return Prediction("hybrid_prior", action, explanation)


BASELINES: Dict[str, Callable[[SampleRecord], Prediction]] = {
    "scene_prior": _scene_prior,
    "text_anchored": _text_anchored,
    "hybrid_prior": _hybrid_prior,
}


def run_baseline(model_name: str, records: List[SampleRecord]) -> List[Prediction]:
    if model_name not in BASELINES:
        raise KeyError(f"Unknown baseline: {model_name}")
    predictor = BASELINES[model_name]
    return [predictor(record) for record in records]

