"""Penyusunan SPL 8x8 homografi dan penyelesaiannya.

Konvensi (sesuai spesifikasi topik):
    (u, v) = koordinat pada citra HASIL (dokumen tegak, "bidang datar")
    (x, y) = koordinat pada FOTO miring
    H memetakan (u, v) -> (x, y), sehingga langsung dipakai untuk *inverse warping*.

        x = (h11 u + h12 v + h13) / (h31 u + h32 v + 1)
        y = (h21 u + h22 v + h23) / (h31 u + h32 v + 1)

Lakukan cross-multiplication dengan penyebut -> persamaan LINIER dalam h:
        h11 u + h12 v + h13 - h31 u x - h32 v x = x
        h21 u + h22 v + h23 - h31 u y - h32 v y = y
Empat pasang titik -> 8 persamaan, 8 bilangan tak diketahui.

Dari rumus ke algoritma (uraian lengkap: docs/PENJELASAN_ALGORITMA.md)
----------------------------------------------------------------------
  (H1) x = (h11 u + h12 v + h13) / (h31 u + h32 v + 1)        <- model proyeksi, h33 dibakukan = 1
  (H2) cross-multiplication: x (h31 u + h32 v + 1) = h11 u + h12 v + h13   -> LINIER dalam h (u, v, x, y diketahui)
  (H3) satu titik -> dua baris A:  [u v 1 0 0 0 -ux -vx | x]  dan  [0 0 0 u v 1 -uy -vy | y]
  (H4) empat titik -> A h = b (8x8)                           -> ``build_system``
  (H5) A h = b diselesaikan Gauss / LU (modul linsolve)       -> ``solve_homography``
  (H6) Hartley: koordinat dipusatkan & diskalakan dulu agar kondisi A baik -> ``_similarity_normalizer``
"""

from __future__ import annotations

import numpy as np

from . import linsolve as ls

METHODS = ("lu", "gauss", "gauss_naive", "lu_naive")


ROW_ORDERS = ("interleaved", "block")


def build_system(target_pts, photo_pts, order: str = "interleaved"):
    """Susun A (8x8) dan b (8) dari 4 pasang titik (u_i,v_i) -> (x_i,y_i).

    order = 'interleaved' (baku): baris [x_1, y_1, x_2, y_2, x_3, y_3, x_4, y_4]
            (persamaan-x titik i, lalu persamaan-y titik i).
    order = 'block': baris [x_1, x_2, x_3, y_1, y_2, y_3, x_4, y_4]; hanya penataan
            ulang baris (solusi h sama persis) -- dipakai di eksperimen karena pada
            urutan ini Gauss TANPA pivoting tidak runtuh seketika.
    Urutan kolom/vektor solusi: h = [h11, h12, h13, h21, h22, h23, h31, h32].
    """
    T = np.asarray(target_pts, dtype=float)
    P = np.asarray(photo_pts, dtype=float)
    if T.shape != (4, 2) or P.shape != (4, 2):
        raise ValueError("diperlukan tepat 4 titik (4x2) untuk masing-masing citra")
    A = np.zeros((8, 8))
    b = np.zeros(8)
    for i in range(4):
        u, v = T[i]                       # titik pada bidang dokumen datar (sudut citra hasil)
        x, y = P[i]                       # pasangannya pada foto miring
        # (H3) persamaan-x:  h11 u + h12 v + h13 - h31 (u x) - h32 (v x) = x
        A[2 * i] = [u, v, 1, 0, 0, 0, -u * x, -v * x]
        b[2 * i] = x
        # (H3) persamaan-y:  h21 u + h22 v + h23 - h31 (u y) - h32 (v y) = y
        A[2 * i + 1] = [0, 0, 0, u, v, 1, -u * y, -v * y]
        b[2 * i + 1] = y
    if order == "block":
        idx = [0, 2, 4, 1, 3, 5, 6, 7]
        A, b = A[idx], b[idx]
    elif order != "interleaved":
        raise ValueError(f"order harus salah satu dari {ROW_ORDERS}")
    return A, b


def h_vector_to_matrix(h):
    """[h11 h12 h13 h21 h22 h23 h31 h32] -> matriks 3x3 dengan h33 = 1."""
    h = np.asarray(h, dtype=float)
    return np.array([[h[0], h[1], h[2]],
                     [h[3], h[4], h[5]],
                     [h[6], h[7], 1.0]])


def _similarity_normalizer(pts):
    """Matriks T (3x3) yang memusatkan titik di (0,0) dan menskalakan jarak rata-rata = sqrt(2).

        c = rerata titik,  d = rerata jarak ke c,  s = sqrt(2) / d
        T = [[s, 0, -s c_x], [0, s, -s c_y], [0, 0, 1]]        (T^-1 = [[1/s, 0, c_x], ...])
    Setelah ini semua koordinat berorde ~1 (bukan ~1000 piksel), sehingga kolom A (u, v, 1, ux, ...)
    berorde sebanding dan kondisi A turun dari ~10^6 ke ~10^1.
    """
    pts = np.asarray(pts, dtype=float)
    c = pts.mean(axis=0)
    d = np.sqrt(np.sum((pts - c) ** 2, axis=1)).mean()
    s = np.sqrt(2.0) / d if d > 0 else 1.0
    T = np.array([[s, 0, -s * c[0]],
                  [0, s, -s * c[1]],
                  [0, 0, 1.0]])
    Tinv = np.array([[1 / s, 0, c[0]],
                     [0, 1 / s, c[1]],
                     [0, 0, 1.0]])
    return T, Tinv


def _solve_spl(A, b, method, tol, dtype=np.float64):
    """Pilih penyelesai SPL. Mengembalikan (h, info_tambahan)."""
    if method == "gauss":
        return ls.gauss_solve(A, b, pivoting=True, tol=tol, dtype=dtype), {}
    if method == "gauss_naive":
        return ls.gauss_solve(A, b, pivoting=False, tol=tol, dtype=dtype), {}
    if method in ("lu", "lu_naive"):
        L, U, perm = ls.lu_decompose(A, pivoting=(method == "lu"), tol=tol, dtype=dtype)
        return ls.lu_solve(L, U, perm, b), {"L": L, "U": U, "perm": perm}
    raise ValueError(f"metode tidak dikenal: {method!r}; pilih salah satu dari {METHODS}")


def solve_homography(target_pts, photo_pts, method: str = "lu", normalize: bool = False,
                     tol: float = 1e-12, order: str = "interleaved", dtype=np.float64):
    """Hitung H (3x3) dari 4 pasang titik.

    method    : 'lu' (PA=LU, pivoting) | 'gauss' (partial pivoting)
                | 'gauss_naive' | 'lu_naive' (tanpa pivoting; untuk eksperimen)
    normalize : True -> normalisasi koordinat (Hartley) sebelum menyusun SPL, lalu
                dikembalikan ke koordinat piksel. Memperbaiki kondisi matriks A.
                Rumus: u' = T_t u, x' = T_p x  ->  H' (dari SPL)  ->  H = T_p^-1 H' T_t,
                lalu H dibagi H[2,2] agar h33 = 1 kembali.
    Mengembalikan (H, info) dengan info = {'A','b','h','residual','L','U','perm',...}.
    """
    T = np.asarray(target_pts, dtype=float)
    P = np.asarray(photo_pts, dtype=float)
    if normalize:
        Tt, _ = _similarity_normalizer(T)
        Tp, Tp_inv = _similarity_normalizer(P)
        Tn = (Tt @ np.vstack([T.T, np.ones(4)]))[:2].T
        Pn = (Tp @ np.vstack([P.T, np.ones(4)]))[:2].T
        A, b = build_system(Tn, Pn, order)
        h, extra = _solve_spl(A, b, method, tol, dtype)
        H = Tp_inv @ h_vector_to_matrix(np.asarray(h, dtype=float)) @ Tt
        H = H / H[2, 2]
    else:
        A, b = build_system(T, P, order)
        h, extra = _solve_spl(A, b, method, tol, dtype)
        H = h_vector_to_matrix(np.asarray(h, dtype=float))
    info = {"A": A, "b": b, "h": h, "residual": ls.residual_norm(A, np.asarray(h, dtype=float), b), **extra}
    return H, info


def apply_homography(H, pts):
    """Terapkan H pada titik (N,2): (u,v) -> (x,y)  dengan pembagian homogen.

    q = H [u, v, 1]^T = [q1, q2, q3]^T   ->   x = q1 / q3,  y = q2 / q3   (rumus H1)
    """
    pts = np.asarray(pts, dtype=float).reshape(-1, 2)
    q = np.hstack([pts, np.ones((len(pts), 1))]) @ np.asarray(H).T
    return q[:, :2] / q[:, 2:3]


def validate_corners(pts, min_rel_area: float = 1e-3):
    """Periksa 4 titik sudut sebelum dipakai: setiap segitiga dari 3 titik harus punya luas
    cukup besar (tidak segaris). Melempar ValueError bila terdeteksi degenerat.

    SPL 8x8 bisa saja "terselesaikan" untuk 3 titik segaris, tetapi H yang dihasilkan
    singular (det H ~ 0) dan tidak dapat dipakai -- pemeriksaan geometri ini menangkapnya.
    """
    P = np.asarray(pts, dtype=float)
    span = float(np.ptp(P, axis=0).max()) ** 2
    for i in range(4):
        a, b, c = (P[j] for j in range(4) if j != i)
        area2 = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
        if area2 < min_rel_area * span:
            raise ValueError("tiga sudut hampir segaris; pilih ulang titik sudut dokumen")
    return True
