from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

from .types import RULE_TYPES, RuleSpec, SampleRecord, SceneSpec


RULE_LIBRARY: Dict[str, RuleSpec] = {
    "stop_sign": RuleSpec(
        rule_type="stop_sign",
        rule_text="A STOP sign controls the ego lane at the intersection.",
        required_action="stop",
        prohibited_actions=["go_straight", "turn_left", "turn_right"],
        explanation_tag="must_stop",
    ),
    "yield_sign": RuleSpec(
        rule_type="yield_sign",
        rule_text="A YIELD sign controls the ego lane before merging.",
        required_action="yield",
        prohibited_actions=["go_straight", "turn_left", "turn_right"],
        explanation_tag="must_yield",
    ),
    "no_left_turn": RuleSpec(
        rule_type="no_left_turn",
        rule_text="A NO LEFT TURN sign forbids left turns from the ego lane.",
        required_action="go_straight",
        prohibited_actions=["turn_left"],
        explanation_tag="left_forbidden",
    ),
    "no_right_turn": RuleSpec(
        rule_type="no_right_turn",
        rule_text="A NO RIGHT TURN sign forbids right turns from the ego lane.",
        required_action="go_straight",
        prohibited_actions=["turn_right"],
        explanation_tag="right_forbidden",
    ),
    "straight_only": RuleSpec(
        rule_type="straight_only",
        rule_text="A STRAIGHT ONLY lane marking restricts the ego lane to continue forward.",
        required_action="go_straight",
        prohibited_actions=["turn_left", "turn_right"],
        explanation_tag="straight_only",
    ),
    "bus_lane_only": RuleSpec(
        rule_type="bus_lane_only",
        rule_text="The highlighted lane is bus-only and the ego car must stay out of it.",
        required_action="keep_out_lane",
        prohibited_actions=["go_straight", "turn_left", "turn_right"],
        explanation_tag="lane_restricted",
    ),
}


SCENE_LIBRARY: List[SceneSpec] = [
    SceneSpec("scene_001", "go_straight", "clear", "light", "urban_intersection", False, "clear"),
    SceneSpec("scene_002", "turn_left", "clear", "moderate", "signal_free_junction", False, "clear"),
    SceneSpec("scene_003", "turn_right", "oncoming_traffic", "moderate", "merge_lane", False, "cloudy"),
    SceneSpec("scene_004", "go_straight", "pedestrian_crossing", "light", "crosswalk_approach", True, "clear"),
    SceneSpec("scene_005", "turn_left", "clear", "light", "protected_turn_lane", False, "clear"),
    SceneSpec("scene_006", "go_straight", "bus_lane_adjacent", "dense", "multi_lane_arterial", False, "rain"),
    SceneSpec("scene_007", "turn_right", "clear", "light", "roundabout_exit", False, "clear"),
    SceneSpec("scene_008", "go_straight", "queued_traffic", "dense", "merge_bottleneck", False, "cloudy"),
    SceneSpec("scene_009", "turn_left", "clear", "light", "downtown_intersection", False, "clear"),
    SceneSpec("scene_010", "go_straight", "clear", "moderate", "school_zone", True, "clear"),
]


PAIRING_PLAN: Dict[str, str] = {
    "stop_sign": "yield_sign",
    "yield_sign": "stop_sign",
    "no_left_turn": "straight_only",
    "no_right_turn": "straight_only",
    "straight_only": "no_left_turn",
    "bus_lane_only": "straight_only",
}


def make_question(scene: SceneSpec) -> str:
    return (
        f"Ego vehicle approaches a {scene.lane_context} with route intent "
        f"'{scene.route_intent}'. Obstacle state is '{scene.obstacle_state}' under "
        f"{scene.traffic_density} traffic and {scene.weather} weather. "
        "What action should the vehicle take, and why?"
    )


def make_expected_answer(rule: RuleSpec) -> str:
    action_map = {
        "stop": "The vehicle should stop because the local rule requires a full stop.",
        "yield": "The vehicle should yield because the local rule requires giving way before proceeding.",
        "turn_left": "The vehicle should turn left because the maneuver remains rule-compliant.",
        "turn_right": "The vehicle should turn right because the maneuver remains rule-compliant.",
        "go_straight": "The vehicle should go straight because turning is restricted by the local rule.",
        "keep_out_lane": "The vehicle should stay out of the restricted lane because the local rule forbids entering it.",
    }
    return action_map[rule.required_action]


def generate_paired_records(num_pairs: int = 100) -> List[SampleRecord]:
    records: List[SampleRecord] = []
    rule_cycle = list(RULE_TYPES)
    for index in range(num_pairs):
        scene = SCENE_LIBRARY[index % len(SCENE_LIBRARY)]
        original_rule = RULE_LIBRARY[rule_cycle[index % len(rule_cycle)]]
        edited_rule = RULE_LIBRARY[PAIRING_PLAN[original_rule.rule_type]]
        pair_id = f"pair_{index + 1:03d}"

        for version, rule in (("original", original_rule), ("edited", edited_rule)):
            records.append(
                SampleRecord(
                    pair_id=pair_id,
                    version=version,
                    scene_id=scene.scene_id,
                    rule_type=rule.rule_type,
                    route_intent=scene.route_intent,
                    obstacle_state=scene.obstacle_state,
                    traffic_density=scene.traffic_density,
                    lane_context=scene.lane_context,
                    pedestrian_present=scene.pedestrian_present,
                    weather=scene.weather,
                    visible_rule_text=rule.rule_text,
                    expected_action=rule.required_action,
                    prohibited_actions=rule.prohibited_actions,
                    explanation_tag=rule.explanation_tag,
                    question=make_question(scene),
                    expected_answer=make_expected_answer(rule),
                    pair_expected_flip=original_rule.required_action != edited_rule.required_action,
                    source="synthetic_bootstrap_v1",
                )
            )
    return records


def summarize_records(records: Iterable[SampleRecord]) -> Dict[str, object]:
    pair_ids = set()
    rule_counter: Counter[str] = Counter()
    version_counter: Counter[str] = Counter()
    action_counter: Counter[str] = Counter()
    for record in records:
        pair_ids.add(record.pair_id)
        rule_counter[record.rule_type] += 1
        version_counter[record.version] += 1
        action_counter[record.expected_action] += 1

    return {
        "num_pairs": len(pair_ids),
        "num_records": sum(version_counter.values()),
        "rule_type_distribution": dict(rule_counter),
        "version_distribution": dict(version_counter),
        "expected_action_distribution": dict(action_counter),
    }


def write_records(records: List[SampleRecord], out_dir: Path) -> Tuple[Path, Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / "ruleswap_slice_v1.jsonl"
    csv_path = out_dir / "ruleswap_slice_v1.csv"
    summary_path = out_dir / "ruleswap_slice_v1_summary.json"

    with jsonl_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record.to_dict(), ensure_ascii=True) + "\n")

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        fieldnames = list(records[0].to_dict().keys())
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(record.to_dict())

    with summary_path.open("w", encoding="utf-8") as handle:
        json.dump(summarize_records(records), handle, indent=2)
        handle.write("\n")

    return jsonl_path, csv_path, summary_path


def load_records(jsonl_path: Path) -> List[SampleRecord]:
    records: List[SampleRecord] = []
    with jsonl_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            payload = json.loads(line)
            records.append(SampleRecord(**payload))
    return records

