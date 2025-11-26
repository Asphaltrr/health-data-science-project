from __future__ import annotations

import logging
import time
from typing import Dict, Iterable, List

import numpy as np

logger = logging.getLogger(__name__)


def measure_latency(func, *args, **kwargs) -> float:
    """Return function execution latency in milliseconds."""
    start = time.perf_counter()
    func(*args, **kwargs)
    end = time.perf_counter()
    return (end - start) * 1000


def compute_psi(actual: Iterable[float], expected_edges: List[float]) -> float:
    """
    Population Stability Index using quantile edges computed on training data.
    expected_edges: list of bin edges including min and max (len = nb_bins+1)
    """
    values = np.array([v for v in actual if v is not None and not np.isnan(v)], dtype=float)
    if values.size == 0:
        return float("nan")
    expected_edges = np.array(expected_edges, dtype=float)
    # histogram counts for expected (uniform bins in quantiles -> expected 1/N each)
    num_bins = len(expected_edges) - 1
    actual_counts, _ = np.histogram(values, bins=expected_edges)
    actual_dist = actual_counts / values.size
    expected_dist = np.full(num_bins, 1 / num_bins)
    epsilon = 1e-6
    psi_values = (actual_dist - expected_dist) * np.log((actual_dist + epsilon) / (expected_dist + epsilon))
    return float(np.sum(psi_values))
