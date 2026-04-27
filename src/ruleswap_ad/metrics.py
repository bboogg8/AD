from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict
from typing import Dict, List

from .baselines import Prediction
from .types import SampleRecord


def explanation_action_consistent(prediction: Prediction, record: SampleRecord) -> bool:
    explanation = prediction.explanation.lower()
    action = prediction.action
    if action == "stop":
        return "stop" in explanation or "must stop" in explanation
    if action == "yield":
        return "yield" in explanation or "giving way" in explanation
    if action == "go_straight":
        return "straight" in explanation or "restricted" in explanation
    if action == "keep_out_lane":
        return "stay out" in explanation or "restricted lane" in explanation or "conflicts" in explanation
    if action == "turn_left":
        return "left" in explanation
    if action == "turn_right":
        return "right" in explanation
    return False


def evaluate_predictions(model_name: str, records: List[SampleRecord], predictions: List[Prediction]) -> Dict[str, object]:
    if len(records) != len(predictions):
        raise ValueError("records and predictions must have identical length")

    pair_groups: Dict[str, Dict[str, Dict[str, object]]] = defaultdict(dict)
    ordinary_correct = 0
    edited_correct = 0
    consistency_correct = 0

    per_record_rows: List[Dict[str, object]] = []

    for record, prediction in zip(records, predictions):
        if record.version == "original" and prediction.action == record.expected_action:
            ordinary_correct += 1
        if record.version == "edited" and prediction.action == record.expected_action:
            edited_correct += 1
        if explanation_action_consistent(prediction, record):
            consistency_correct += 1

        pair_groups[record.pair_id][record.version] = {
            "record": record,
            "prediction": prediction,
        }
        per_record_rows.append(
            {
                "pair_id": record.pair_id,
                "version": record.version,
                "model_name": model_name,
                "expected_action": record.expected_action,
                "predicted_action": prediction.action,
                "rule_type": record.rule_type,
                "is_correct": prediction.action == record.expected_action,
                "explanation_consistent": explanation_action_consistent(prediction, record),
            }
        )

    num_original = sum(1 for record in records if record.version == "original")
    num_edited = sum(1 for record in records if record.version == "edited")
    num_pairs = len(pair_groups)

    action_flip_correct = 0
    sensitivity_hits = 0
    flip_denominator = 0

    for pair_id, payload in pair_groups.items():
        if "original" not in payload or "edited" not in payload:
            raise ValueError(f"Incomplete pair: {pair_id}")
        original_record = payload["original"]["record"]
        edited_record = payload["edited"]["record"]
        original_prediction = payload["original"]["prediction"]
        edited_prediction = payload["edited"]["prediction"]

        if original_record.pair_expected_flip:
            flip_denominator += 1
            if original_prediction.action != edited_prediction.action:
                sensitivity_hits += 1
            if edited_prediction.action == edited_record.expected_action and original_prediction.action != edited_prediction.action:
                action_flip_correct += 1

    metrics = {
        "model_name": model_name,
        "num_pairs": num_pairs,
        "ordinary_accuracy": ordinary_correct / max(num_original, 1),
        "edited_accuracy": edited_correct / max(num_edited, 1),
        "rule_sensitivity": sensitivity_hits / max(flip_denominator, 1),
        "action_flip_correctness": action_flip_correct / max(flip_denominator, 1),
        "explanation_action_consistency": consistency_correct / max(len(records), 1),
    }

    return {
        "metrics": metrics,
        "per_record": per_record_rows,
    }

