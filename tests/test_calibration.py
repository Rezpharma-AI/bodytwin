# tests\test_calibration.py
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from calibration import N_BINS, calib_table, ece  # noqa: E402


def _old_ece(y, p):
    """Reference: the pre-fix quantile-only implementation."""
    edges = np.unique(np.quantile(p, np.linspace(0, 1, N_BINS + 1)))
    idx = np.clip(np.searchsorted(edges, p, side="right") - 1, 0, len(edges) - 2)
    total = 0.0
    for b in np.unique(idx):
        m = idx == b
        total += m.mean() * abs(p[m].mean() - y[m].mean())
    return float(total)


def test_binary_predictor_bins_by_value():
    p = np.array([0, 0, 1, 1, 1], float)
    y = np.array([1, 0, 0, 1, 1], float)
    t = calib_table(y, p)
    assert len(t) == 2
    assert sorted(t["n"]) == [2, 3]
    assert sorted(t["predicted"]) == [0.0, 1.0]


def test_bin_counts_sum_to_n():
    rng = np.random.default_rng(0)
    p = rng.uniform(size=500)
    y = (rng.uniform(size=500) < p).astype(float)
    assert calib_table(y, p)["n"].sum() == 500


def test_binary_ece_sees_within_level_miscalibration():
    # 11 rows, 6 with p=0 and 5 with p=1. Every quantile lands on a tied value,
    # which is the case that collapsed to one bin in the real persistence run.
    p = np.array([0] * 6 + [1] * 5, float)
    y = np.array([1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0], float)
    # Old code: one bin, |mean p - mean y| = |5/11 - 6/11| = 1/11
    assert abs(_old_ece(y, p) - 1 / 11) < 1e-12
    # New code: level 0 gap 0.5 (weight 6/11), level 1 gap 0.4 (weight 5/11) = 5/11
    assert abs(ece(y, p) - 5 / 11) < 1e-12


def test_perfect_binary_calibration_is_zero():
    p = np.array([0, 0, 1, 1], float)
    assert ece(p.copy(), p) == 0.0


def test_continuous_ece_matches_previous_implementation():
    rng = np.random.default_rng(1)
    p = rng.uniform(size=3835)
    y = (rng.uniform(size=3835) < p).astype(float)
    assert abs(ece(y, p) - _old_ece(y, p)) < 1e-12