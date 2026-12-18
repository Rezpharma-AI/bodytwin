"""Calibration metrics shared by the baseline and external-validation runs.

Predictions with at most N_BINS distinct values (for example the binary
persistence baseline) are binned by exact value. Continuous predictions use
quantile bins, as before, so results for the logistic models do not change.
"""
import numpy as np
import pandas as pd

N_BINS = 10


def bin_index(p: np.ndarray, n_bins: int = N_BINS) -> np.ndarray:
    p = np.asarray(p, dtype=float)
    uniq = np.unique(p)
    if len(uniq) <= n_bins:
        return np.searchsorted(uniq, p)
    edges = np.unique(np.quantile(p, np.linspace(0, 1, n_bins + 1)))
    return np.clip(np.searchsorted(edges, p, side="right") - 1, 0, len(edges) - 2)


def ece(y: np.ndarray, p: np.ndarray) -> float:
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    idx = bin_index(p)
    total = 0.0
    for b in np.unique(idx):
        m = idx == b
        total += m.mean() * abs(p[m].mean() - y[m].mean())
    return float(total)


def calib_table(y: np.ndarray, p: np.ndarray) -> pd.DataFrame:
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    idx = bin_index(p)
    rows = []
    for b in np.unique(idx):
        m = idx == b
        rows.append({"bin": int(b), "n": int(m.sum()),
                     "predicted": round(float(p[m].mean()), 3),
                     "observed": round(float(y[m].mean()), 3)})
    return pd.DataFrame(rows)