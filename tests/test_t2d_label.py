# tests\test_t2d_label.py
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from t2d_dataset import label_next_visit  # noqa: E402


def _visits():
    return pd.DataFrame({
        "patient_ref": ["p1", "p1", "p1", "p2"],
        "hba1c": [6.5, 8.2, 7.5, 7.2],
    })


def test_label_at_7_percent():
    _, label = label_next_visit(_visits(), 7.0)
    assert label.iloc[0] == 1.0      # 8.2 >= 7
    assert label.iloc[1] == 1.0      # 7.5 >= 7
    assert pd.isna(label.iloc[2])    # no next visit


def test_label_at_8_percent():
    _, label = label_next_visit(_visits(), 8.0)
    assert label.iloc[0] == 1.0      # 8.2 >= 8
    assert label.iloc[1] == 0.0      # 7.5 < 8
    assert pd.isna(label.iloc[2])


def test_next_visit_does_not_cross_patients():
    next_hba1c, _ = label_next_visit(_visits(), 7.0)
    assert pd.isna(next_hba1c.iloc[3])  # p2 has a single visit
