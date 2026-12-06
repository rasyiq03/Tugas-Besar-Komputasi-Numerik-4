"""Penyelesaian Sistem Persamaan Linier (SPL) A x = b -- ditulis dari dasar.

Isi modul
---------
* ``gauss_solve``      : Eliminasi Gauss (opsi partial pivoting / naif).
* ``lu_decompose``     : Dekomposisi LU (P A = L U, opsi partial pivoting).
* ``lu_solve``         : Substitusi maju + substitusi balik memakai L dan U.
* ``invert_gauss`` / ``invert_lu`` : invers matriks, untuk menghitung bilangan kondisi.
* ``OpCounter``        : penghitung operasi aritmetika (untuk analisis kompleksitas).

Larangan tugas: tidak boleh memakai ``numpy.linalg.solve`` / ``inv`` / ``lu`` dsb.
NumPy hanya dipakai sebagai wadah array dan untuk operasi baris vektor
(``A[i, k:] -= m * A[k, k:]``). Pemanggilan ``numpy.linalg`` hanya ada di
berkas pengujian/eksperimen sebagai *pembanding* (validasi), bukan di modul ini.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


class SingularMatrixError(ArithmeticError):
    """Dilempar saat pivot bernilai (hampir) nol sehingga SPL tidak dapat diselesaikan.

    Atribut ``step`` = indeks pivot (mulai 0) tempat kegagalan terjadi.
    """

    def __init__(self, message: str, step: int | None = None):
        super().__init__(message)
        self.step = step


@dataclass
class OpCounter:
    """Menghitung operasi floating point.

    ``muldiv``  : jumlah perkalian + pembagian
    ``addsub``  : jumlah penjumlahan + pengurangan
    ``swaps``   : jumlah pertukaran baris (pivoting)
    """

    muldiv: int = 0
    addsub: int = 0
    swaps: int = 0

    @property
    def flops(self) -> int:
        return self.muldiv + self.addsub

    def reset(self) -> None:
        self.muldiv = self.addsub = self.swaps = 0


# ----------------------------------------------------------------------------
# Substitusi segitiga
# ----------------------------------------------------------------------------
def forward_substitution(L, b, unit_diagonal=True, counter: OpCounter | None = None):
    """Selesaikan L y = b, L segitiga bawah.

    y_i = (b_i - sum_{j<i} L_ij y_j) / L_ii        (L_ii = 1 bila ``unit_diagonal``)
    """
    n = len(b)
    y = np.zeros(n, dtype=np.result_type(L, b))
    for i in range(n):
        s = b[i]
        if i > 0:
            s = s - np.dot(L[i, :i], y[:i])
            if counter:
                counter.muldiv += i
                counter.addsub += i
        if not unit_diagonal:
            if L[i, i] == 0.0:
                raise SingularMatrixError(f"L[{i},{i}] = 0 pada substitusi maju")
            s = s / L[i, i]
            if counter:
                counter.muldiv += 1
        y[i] = s
    return y


def back_substitution(U, y, tol: float = 0.0, counter: OpCounter | None = None):
    """Selesaikan U x = y, U segitiga atas.

    x_i = (y_i - sum_{j>i} U_ij x_j) / U_ii
    """
    n = len(y)
    x = np.zeros(n, dtype=np.result_type(U, y))
    for i in range(n - 1, -1, -1):
        s = y[i]
        if i < n - 1:
            s = s - np.dot(U[i, i + 1:], x[i + 1:])
            if counter:
                counter.muldiv += n - 1 - i
                counter.addsub += n - 1 - i
        if abs(U[i, i]) <= tol:
            raise SingularMatrixError(f"U[{i},{i}] = {U[i, i]:.3e} (<= tol) pada substitusi balik")
        x[i] = s / U[i, i]
        if counter:
            counter.muldiv += 1
    return x


def _relative_tol(A, tol_rel: float) -> float:
    """Ambang pivot absolut = tol_rel * max|A|  (0 -> hanya pivot nol-persis yang ditolak)."""
    return tol_rel * float(np.max(np.abs(A)))


# ----------------------------------------------------------------------------
# Eliminasi Gauss
# ----------------------------------------------------------------------------
def gauss_eliminate(A, b, pivoting: bool = True, tol: float = 1e-12,
                    counter: OpCounter | None = None, dtype=np.float64):
    """Triangularisasi maju pada matriks augmentasi [A | b].

    Parameter
    ---------
    pivoting : True  -> *partial pivoting* (pivot = |a_ik| terbesar pada kolom k, i >= k)
               False -> Gauss naif (pivot selalu a_kk apa adanya)
    tol      : ambang *relatif* (terhadap max|A|); pivot dengan |pivot| <= tol*max|A|
               dianggap nol -> SingularMatrixError. ``tol=0`` hanya menolak pivot
               yang persis 0.0 (dipakai di eksperimen untuk melihat perilaku mentah).
    dtype    : tipe floating point seluruh perhitungan (float64 baku; float32 dipakai
               di eksperimen untuk memperlihatkan pengaruh kondisi matriks).

    Mengembalikan (U, c, n_swap): sistem ekuivalen U x = c dengan U segitiga atas.
    """
    A = np.array(A, dtype=dtype)          # salinan: tidak merusak input
    b = np.array(b, dtype=dtype)
    n = A.shape[0]
    if A.shape != (n, n) or b.shape != (n,):
        raise ValueError("A harus n x n dan b berukuran n")
    thr = _relative_tol(A, tol)
    n_swap = 0

    for k in range(n - 1):
        if pivoting:
            p = k + int(np.argmax(np.abs(A[k:, k])))     # indeks baris pivot
            if p != k:
                A[[k, p]] = A[[p, k]]
                b[[k, p]] = b[[p, k]]
                n_swap += 1
                if counter:
                    counter.swaps += 1
        if abs(A[k, k]) <= thr:
            raise SingularMatrixError(
                f"pivot ke-{k} = {A[k, k]:.3e} (<= {thr:.3e}); matriks singular / pivot nol", step=k)
        for i in range(k + 1, n):
            m = A[i, k] / A[k, k]                         # pengali m_ik
            A[i, k:] -= m * A[k, k:]
            b[i] -= m * b[k]
            A[i, k] = 0.0
            if counter:
                counter.muldiv += 1 + (n - k)            # 1 bagi + (n-k-1)+1 kali
                counter.addsub += n - k
    if abs(A[n - 1, n - 1]) <= thr:
        raise SingularMatrixError(f"pivot terakhir = {A[n - 1, n - 1]:.3e}; matriks singular", step=n - 1)
    return A, b, n_swap


def gauss_solve(A, b, pivoting: bool = True, tol: float = 1e-12,
                counter: OpCounter | None = None, dtype=np.float64):
    """Selesaikan A x = b dengan Eliminasi Gauss + substitusi balik."""
    U, c, _ = gauss_eliminate(A, b, pivoting=pivoting, tol=tol, counter=counter, dtype=dtype)
    return back_substitution(U, c, tol=0.0, counter=counter)


# ----------------------------------------------------------------------------
# Dekomposisi LU
# ----------------------------------------------------------------------------
def lu_decompose(A, pivoting: bool = True, tol: float = 1e-12,
                 counter: OpCounter | None = None, dtype=np.float64):
    """Dekomposisi LU (metode Doolittle / hasil rekaman eliminasi Gauss).

    Mengembalikan (L, U, perm) dengan ``A[perm] = L @ U``, yaitu P A = L U.
    L segitiga bawah berdiagonal 1 yang elemen bawahnya berisi pengali m_ik,
    U segitiga atas hasil eliminasi. Tanpa pivoting ``perm = [0..n-1]``.
    """
    A = np.array(A, dtype=dtype)
    n = A.shape[0]
    if A.shape != (n, n):
        raise ValueError("A harus persegi")
    thr = _relative_tol(A, tol)
    perm = np.arange(n)
    L = np.eye(n, dtype=dtype)
    U = A.copy()

    for k in range(n - 1):
        if pivoting:
            p = k + int(np.argmax(np.abs(U[k:, k])))
            if p != k:
                U[[k, p]] = U[[p, k]]
                perm[[k, p]] = perm[[p, k]]
                if k > 0:                      # tukar pengali yang sudah tersimpan
                    L[[k, p], :k] = L[[p, k], :k]
                if counter:
                    counter.swaps += 1
        if abs(U[k, k]) <= thr:
            raise SingularMatrixError(
                f"pivot ke-{k} = {U[k, k]:.3e} (<= {thr:.3e}); matriks singular / pivot nol", step=k)
        for i in range(k + 1, n):
            m = U[i, k] / U[k, k]
            L[i, k] = m
            U[i, k:] -= m * U[k, k:]
            U[i, k] = 0.0
            if counter:
                counter.muldiv += 1 + (n - k - 1)
                counter.addsub += n - k - 1
    if abs(U[n - 1, n - 1]) <= thr:
        raise SingularMatrixError(f"pivot terakhir = {U[n - 1, n - 1]:.3e}; matriks singular", step=n - 1)
    return L, U, perm


def lu_solve(L, U, perm, b, counter: OpCounter | None = None):
    """Selesaikan A x = b dari faktor (L, U, perm):  L y = P b  lalu  U x = y."""
    pb = np.asarray(b, dtype=U.dtype)[perm]
    y = forward_substitution(L, pb, unit_diagonal=True, counter=counter)
    return back_substitution(U, y, tol=0.0, counter=counter)


# ----------------------------------------------------------------------------
# Invers & bilangan kondisi
# ----------------------------------------------------------------------------
def invert_gauss(A, pivoting: bool = True, counter: OpCounter | None = None):
    """Invers dengan n kali Eliminasi Gauss penuh (satu per kolom matriks identitas)."""
    n = A.shape[0]
    inv = np.zeros((n, n))
    for j in range(n):
        e = np.zeros(n)
        e[j] = 1.0
        inv[:, j] = gauss_solve(A, e, pivoting=pivoting, counter=counter)
    return inv


def invert_lu(A, counter: OpCounter | None = None):
    """Invers dengan SATU dekomposisi LU lalu n kali substitusi (keunggulan LU)."""
    n = A.shape[0]
    L, U, perm = lu_decompose(A, pivoting=True, counter=counter)
    inv = np.zeros((n, n))
    for j in range(n):
        e = np.zeros(n)
        e[j] = 1.0
        inv[:, j] = lu_solve(L, U, perm, e, counter=counter)
    return inv


def norm1(M) -> float:
    """Norma-1 matriks = jumlah kolom absolut maksimum."""
    return float(np.max(np.sum(np.abs(M), axis=0)))


def cond1(A) -> float:
    """Bilangan kondisi  kappa_1(A) = ||A||_1 * ||A^-1||_1  (invers via LU buatan sendiri)."""
    return norm1(A) * norm1(invert_lu(A))


def residual_norm(A, x, b) -> float:
    """Norma-2 residual ||A x - b||_2 (ukuran kecocokan solusi terhadap SPL)."""
    r = np.asarray(A) @ np.asarray(x) - np.asarray(b)
    return float(np.sqrt(np.sum(r * r)))
