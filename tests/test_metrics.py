import numpy as np
import pytest
from sklearn.metrics import roc_auc_score
from train_job import review_metrics


def test_stable_order_and_full_auc():
    y = [1, 0, 0, 1]
    scores = [0.8, 0.8, 0.1, 0.2]
    result = review_metrics(y, scores, 1)
    assert result["hits"] == 1
    assert result["false_alarms"] == 0
    assert result["recall_at_k"] == 0.5
    assert result["roc_auc"] == roc_auc_score(y, scores)


def test_entire_queue():
    result = review_metrics([0, 1, 1], [0.3, 0.2, 0.1], 3)
    assert result["hits"] == 2
    assert result["false_alarms"] == 1
    assert result["recall_at_k"] == 1


@pytest.mark.parametrize(
    "y,scores,k",
    [([0, 1], [0.2], 1), ([0, 1], [np.nan, 0], 1), ([0, 1], [0, 1], 0), ([0, 0], [0, 1], 1)],
)
def test_invalid_inputs(y, scores, k):
    with pytest.raises(ValueError):
        review_metrics(y, scores, k)
