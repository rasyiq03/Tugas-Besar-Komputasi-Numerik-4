"""Penyelesai SPL aritmetika rasional EKSAK (``fractions.Fraction``) -- hanya sebagai kebenaran dasar.

Dipakai di eksperimen untuk mengukur galat sebenarnya dari solusi floating point
(float64 -> Fraction konversinya eksak, sehingga SPL yang diselesaikan identik dengan
SPL yang diterima solver float, hanya tanpa galat pembulatan).
"""

from __future__ import annotations

from fractions import Fraction

import numpy as np


def solve_exact(A, b):
    n = len(b)
    M = [[Fraction(float(A[i][j])) for j in range(n)] + [Fraction(float(b[i]))] for i in range(n)]
    for k in range(n):
        p = next((i for i in range(k, n) if M[i][k] != 0), None)
        if p is None:
            raise ZeroDivisionError("matriks singular (eksak)")
        M[k], M[p] = M[p], M[k]
        for i in range(k + 1, n):
            m = M[i][k] / M[k][k]
            if m:
                M[i] = [a - m * c for a, c in zip(M[i], M[k])]
    x = [Fraction(0)] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return np.array([float(v) for v in x]), x
