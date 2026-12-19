# tests\test_t2d_baseline.py
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from t2d_baseline import oe_ratio_ci  # noqa: E402


def test_ci_contains_one_when_observed_matches_expected():
    ratio, lo, hi = oe_ratio_ci(24, 24.0)
    assert ratio == 1.0
    assert lo < 1.0 < hi


def test_ci_excludes_one_for_large_gap():
    ratio, lo, hi = oe_ratio_ci(100, 50.0)
    assert ratio == 2.0
    assert lo > 1.0


def test_zero_observed_gives_zero_lower_bound():
    _, lo, hi = oe_ratio_ci(0, 5.0)
    assert lo == 0.0
    assert hi > 0.0
