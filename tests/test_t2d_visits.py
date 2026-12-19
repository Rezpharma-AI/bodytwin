# tests\test_t2d_visits.py
import pathlib
import sys

import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from t2d_visits import is_controlled, is_plausible_hba1c  # noqa: E402


@pytest.mark.parametrize("value, expected", [(6.9, True), (7.0, False), (8.1, False)])
def test_control_threshold_is_strictly_below_7(value, expected):
    assert is_controlled(value) is expected


@pytest.mark.parametrize("value, expected", [
    (5.5, True),
    (2.5, True),   # observed minimum is 2.26 %
    (0.5, False),
    (85.0, False),   # mmol/mol values would be rejected, not mis-scored
    (float("nan"), False),
    (pd.NA, False),
])
def test_plausible_hba1c_bounds(value, expected):
    assert is_plausible_hba1c(value) is expected
