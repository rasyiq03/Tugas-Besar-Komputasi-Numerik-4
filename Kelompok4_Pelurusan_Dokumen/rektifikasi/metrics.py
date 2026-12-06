"""Metrik galat."""

from __future__ import annotations

import numpy as np


def mse(a, b) -> float:
    d = np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)
    return float(np.mean(d * d))


def psnr(a, b, peak: float = 255.0) -> float:
    m = mse(a, b)
    return float("inf") if m == 0 else float(10.0 * np.log10(peak * peak / m))


def rel_error(x, x_ref) -> float:
    """Galat relatif ||x - x_ref||_2 / ||x_ref||_2."""
    x = np.asarray(x, dtype=float)
    x_ref = np.asarray(x_ref, dtype=float)
    return float(np.linalg.norm(x - x_ref) / np.linalg.norm(x_ref))


def corner_error(p, q) -> float:
    """Rata-rata jarak Euclid antar titik sudut (piksel)."""
    d = np.asarray(p, dtype=float) - np.asarray(q, dtype=float)
    return float(np.mean(np.sqrt(np.sum(d * d, axis=1))))
