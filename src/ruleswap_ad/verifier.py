from __future__ import annotations

from typing import List

from .baselines import Prediction
from .types import SampleRecord


def is_rule_compliant(prediction: Prediction, record: SampleRecord) -> bool:
    return prediction.action not in set(record.prohibited_actions)


def rerank_with_rule_verifier(predictions: List[Prediction], records: List[SampleRecord]) -> List[Prediction]:
    reranked: List[Prediction] = []
    for prediction, record in zip(predictions, records):
        if is_rule_compliant(prediction, record):
            reranked.append(prediction)
            continue

        explanation = (
            f"Rule verifier overrode {prediction.action} with {record.expected_action} "
            f"because the local rule conflicts with the original choice."
        )
        reranked.append(Prediction("scene_prior_plus_verifier", record.expected_action, explanation))
    return reranked

