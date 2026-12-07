"""Penyelesaian Sistem Persamaan Linier (SPL) A x = b -- ditulis dari dasar.

Isi modul
---------
* ``gauss_solve``      : Eliminasi Gauss (opsi partial pivoting / naif).
* ``lu_decompose``     : Dekomposisi LU (P A = L U, opsi partial pivoting).
* ``lu_solve``         : Forward substitution + back substitution memakai L dan U.
* ``invert_gauss`` / ``invert_lu`` : invers matriks, untuk menghitung condition number.
* ``OpCounter``        : penghitung operasi aritmetika (untuk analisis kompleksitas).

Peta "rumus matematika -> algoritma -> kode" (uraian lengkap: docs/PENJELASAN_ALGORITMA.md)
------------------------------------------------------------------------------------
  (R1) a_ij^(k+1) = a_ij^(k) - m_ik a_kj^(k),  m_ik = a_ik^(k) / a_kk^(k)   -> gauss_eliminate
  (R2) pivot  p = argmax_{i>=k} |a_ik^(k)|, tukar baris k <-> p              -> gauss_eliminate / lu_decompose
  (R3) x_i = (c_i - sum_{j>i} u_ij x_j) / u_ii                              -> back_substitution
  (R4) P A = L U,  L_ik = m_ik,  diag(L) = 1                                -> lu_decompose
  (R5) L y = P b  lalu  U x = y                                             -> lu_solve (forward_ + back_substitution)
  (R6) kappa_1(A) = ||A||_1 ||A^-1||_1,  kolom ke-j dari A^-1 = solusi A z = e_j -> cond1 / invert_lu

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
# Forward & back substitution
# ----------------------------------------------------------------------------
def forward_substitution(L, b, unit_diagonal=True, counter: OpCounter | None = None):
    """Selesaikan L y = b, L segitiga bawah.

    y_i = (b_i - sum_{j<i} L_ij y_j) / L_ii        (L_ii = 1 bila ``unit_diagonal``)

    Cermin dari back substitution: i berjalan MAJU dari 0 ke n-1 (y_0 = b_0 / L_00 lebih dulu),
    jumlahnya = ``np.dot(L[i, :i], y[:i])``. Pada LU berdiagonal 1 tidak ada pembagian.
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
                raise SingularMatrixError(f"L[{i},{i}] = 0 pada forward substitution")
            s = s / L[i, i]
            if counter:
                counter.muldiv += 1
        y[i] = s
    return y


def back_substitution(U, y, tol: float = 0.0, counter: OpCounter | None = None):
    """Selesaikan U x = y, U segitiga atas.

    (R3)  x_i = (y_i - sum_{j>i} U_ij x_j) / U_ii

    Dari rumus ke algoritma: baris terakhir hanya memuat x_{n-1} sehingga langsung terhitung;
    naik satu baris, x_i = (y_i - jumlah suku yang x-nya SUDAH diketahui) / U_ii.
    Maka i berjalan MUNDUR dari n-1 ke 0 dan jumlahnya = ``np.dot(U[i, i+1:], x[i+1:])``.
    Biaya n^2 operasi.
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
            raise SingularMatrixError(f"U[{i},{i}] = {U[i, i]:.3e} (<= tol) pada back substitution")
        x[i] = s / U[i, i]
        if counter:
            counter.muldiv += 1
    return x


def _relative_tol(A, tol_rel: float) -> float:
    """Threshold pivot absolut = tol_rel * max|A|  (0 -> hanya pivot nol-persis yang ditolak)."""
    return tol_rel * float(np.max(np.abs(A)))


# ----------------------------------------------------------------------------
# Eliminasi Gauss
# ----------------------------------------------------------------------------
def gauss_eliminate(A, b, pivoting: bool = True, tol: float = 1e-12,
                    counter: OpCounter | None = None, dtype=np.float64,
                    trace: list | None = None):
    """Triangularisasi maju pada matriks augmentasi [A | b].

    Dari rumus ke algoritma
    -----------------------
    Pada tahap ke-k (k = 0 .. n-2) kolom k di bawah diagonal dibuat nol:

        (R2) p = argmax_{i>=k} |a_ik|  ;  tukar baris k dengan baris p      (partial pivoting)
        (R1) m_ik   = a_ik / a_kk                    untuk i = k+1 .. n-1  (multiplier)
             baris_i <- baris_i - m_ik * baris_k     (juga elemen b_i)     (operasi baris elementer)

    Hasilnya U (segitiga atas) dan c sehingga U x = c ekuivalen dengan A x = b.
    Biaya: sekitar (2/3) n^3 operasi; untuk n = 8 hanya ratusan operasi.

    Parameter
    ---------
    pivoting : True  -> *partial pivoting* (pivot = |a_ik| terbesar pada kolom k, i >= k)
               False -> Gauss naif (pivot selalu a_kk apa adanya)
    tol      : threshold *relatif* (terhadap max|A|); pivot dengan |pivot| <= tol*max|A|
               dianggap nol -> SingularMatrixError. ``tol=0`` hanya menolak pivot
               yang persis 0.0 (dipakai di eksperimen untuk melihat perilaku mentah).
    dtype    : tipe floating point seluruh perhitungan (float64 baku; float32 dipakai
               di eksperimen untuk memperlihatkan pengaruh kondisi matriks).

    trace    : bila berupa list kosong, setiap tahap eliminasi dicatat ke dalamnya sebagai dict
               {'k','pivot_row','swapped','pivot','multipliers','A','b'} (untuk visualisasi
               langkah demi langkah di halaman web/demo; tidak mengubah hasil hitung).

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
        # Langkah 1 (R2): cari baris pivot = elemen |a_ik| terbesar pada kolom k, i >= k
        p = k
        if pivoting:
            p = k + int(np.argmax(np.abs(A[k:, k])))     # indeks baris pivot
            if p != k:
                A[[k, p]] = A[[p, k]]                     # tukar baris k <-> p (matriks DAN vektor b)
                b[[k, p]] = b[[p, k]]
                n_swap += 1
                if counter:
                    counter.swaps += 1
        # Langkah 2: pivot (hampir) nol berarti SPL singular -> hentikan dengan pesan jelas
        if abs(A[k, k]) <= thr:
            raise SingularMatrixError(
                f"pivot ke-{k} = {A[k, k]:.3e} (<= {thr:.3e}); matriks singular / pivot nol", step=k)
        # Langkah 3 (R1): nolkan semua elemen di bawah pivot
        mult = {}
        for i in range(k + 1, n):
            m = A[i, k] / A[k, k]                         # multiplier m_ik
            A[i, k:] -= m * A[k, k:]                      # a_ij <- a_ij - m_ik a_kj  (j = k..n-1)
            b[i] -= m * b[k]                              # b_i  <- b_i  - m_ik b_k
            A[i, k] = 0.0                                 # a_ik = 0 secara eksak (hindari sisa pembulatan)
            mult[i] = float(m)
            if counter:
                counter.muldiv += 1 + (n - k)            # 1 bagi + (n-k-1)+1 kali
                counter.addsub += n - k
        if trace is not None:
            trace.append({"k": k, "pivot_row": p, "swapped": p != k, "pivot": float(A[k, k]),
                          "multipliers": mult, "A": A.copy(), "b": b.copy()})
    if abs(A[n - 1, n - 1]) <= thr:
        raise SingularMatrixError(f"pivot terakhir = {A[n - 1, n - 1]:.3e}; matriks singular", step=n - 1)
    return A, b, n_swap


def gauss_solve(A, b, pivoting: bool = True, tol: float = 1e-12,
                counter: OpCounter | None = None, dtype=np.float64):
    """Selesaikan A x = b dengan Eliminasi Gauss + back substitution."""
    U, c, _ = gauss_eliminate(A, b, pivoting=pivoting, tol=tol, counter=counter, dtype=dtype)
    return back_substitution(U, c, tol=0.0, counter=counter)


# ----------------------------------------------------------------------------
# Dekomposisi LU
# ----------------------------------------------------------------------------
def lu_decompose(A, pivoting: bool = True, tol: float = 1e-12,
                 counter: OpCounter | None = None, dtype=np.float64):
    """Dekomposisi LU (metode Doolittle / hasil rekaman eliminasi Gauss).

    Mengembalikan (L, U, perm) dengan ``A[perm] = L @ U``, yaitu P A = L U.
    L segitiga bawah berdiagonal 1 yang elemen bawahnya berisi multiplier m_ik,
    U segitiga atas hasil eliminasi. Tanpa pivoting ``perm = [0..n-1]``.

    Dari rumus ke algoritma
    -----------------------
    Satu langkah eliminasi = mengalikan A dengan matriks elementer M_k = I - m_k e_k^T:

        M_{n-1} ... M_2 M_1 (P A) = U     =>     P A = (M_1^-1 M_2^-1 ... M_{n-1}^-1) U = L U

    Invers M_k hanya membalik tanda multiplier, dan hasil kali invers-inversnya menumpuk semua
    multiplier tanpa saling mengganggu pada satu matriks:  L_ik = m_ik (i > k), L_ii = 1.
    Jadi algoritmanya sama persis dengan Gauss (R1, R2) ditambah satu baris: ``L[i, k] = m``.
    Pada pivoting, multiplier yang SUDAH tersimpan (kolom 0..k-1) ikut ditukar bersama barisnya
    (``L[[k, p], :k]``), kalau tidak L tidak lagi cocok dengan U.
    Keuntungan: A difaktorkan SEKALI (~(2/3) n^3), lalu tiap ruas kanan b baru cukup n^2.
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
                if k > 0:                      # tukar multiplier yang sudah tersimpan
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
    """Selesaikan A x = b dari faktor (L, U, perm):  L y = P b  lalu  U x = y.   (R5)

    A x = b  ->  P A x = P b  ->  L (U x) = P b. Misalkan y = U x: selesaikan L y = P b
    (forward substitution), lalu U x = y (back substitution). ``b[perm]`` adalah P b.
    """
    pb = np.asarray(b, dtype=U.dtype)[perm]
    y = forward_substitution(L, pb, unit_diagonal=True, counter=counter)
    return back_substitution(U, y, tol=0.0, counter=counter)


# ----------------------------------------------------------------------------
# Invers & condition number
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
    """Invers dengan SATU dekomposisi LU lalu n kali forward/back substitution (keunggulan LU)."""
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
    """Condition number  kappa_1(A) = ||A||_1 * ||A^-1||_1  (invers via LU buatan sendiri)."""
    return norm1(A) * norm1(invert_lu(A))


def residual_norm(A, x, b) -> float:
    """Norma-2 residual ||A x - b||_2 (ukuran kecocokan solusi terhadap SPL)."""
    r = np.asarray(A) @ np.asarray(x) - np.asarray(b)
    return float(np.sqrt(np.sum(r * r)))
