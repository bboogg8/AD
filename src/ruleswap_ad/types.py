from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List


ACTIONS = [
    "stop",
    "yield",
    "turn_left",
    "turn_right",
    "go_straight",
    "keep_out_lane",
]

RULE_TYPES = [
    "stop_sign",
    "yield_sign",
    "no_left_turn",
    "no_right_turn",
    "straight_only",
    "bus_lane_only",
]


@dataclass(frozen=True)
class RuleSpec:
    rule_type: str
    rule_text: str
    required_action: str
    prohibited_actions: List[str]
    explanation_tag: str


@dataclass(frozen=True)
class SceneSpec:
    scene_id: str
    route_intent: str
    obstacle_state: str
    traffic_density: str
    lane_context: str
    pedestrian_present: bool
    weather: str


@dataclass(frozen=True)
class SampleRecord:
    pair_id: str
    version: str
    scene_id: str
    rule_type: str
    route_intent: str
    obstacle_state: str
    traffic_density: str
    lane_context: str
    pedestrian_present: bool
    weather: str
    visible_rule_text: str
    expected_action: str
    prohibited_actions: List[str]
    explanation_tag: str
    question: str
    expected_answer: str
    pair_expected_flip: bool
    source: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)

