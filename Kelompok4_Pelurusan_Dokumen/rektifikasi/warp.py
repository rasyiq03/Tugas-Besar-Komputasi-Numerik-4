"""Inverse warping dengan interpolasi (nearest / bilinear) dari dasar."""

from __future__ import annotations

import numpy as np


def sample_nearest(img, x, y, fill=0.0):
    """Ambil piksel terdekat. Titik di luar citra diisi ``fill``."""
    h, w = img.shape[:2]
    xi = np.rint(x).astype(np.int64)
    yi = np.rint(y).astype(np.int64)
    inside = (xi >= 0) & (xi <= w - 1) & (yi >= 0) & (yi <= h - 1)
    out = np.full(x.shape + img.shape[2:], fill, dtype=np.float64)
    out[inside] = img[yi[inside], xi[inside]]
    return out


def sample_bilinear(img, x, y, fill=0.0):
    """Interpolasi bilinear:

        f(x,y) = (1-a)(1-b) f00 + a(1-b) f10 + (1-a) b f01 + a b f11
        dengan a = x - x0,  b = y - y0
    Titik di luar [0,w-1]x[0,h-1] diisi ``fill``.
    """
    h, w = img.shape[:2]
    inside = (x >= 0) & (x <= w - 1) & (y >= 0) & (y <= h - 1)
    xs = np.where(inside, x, 0.0)
    ys = np.where(inside, y, 0.0)
    x0 = np.minimum(np.floor(xs).astype(np.int64), w - 2)
    y0 = np.minimum(np.floor(ys).astype(np.int64), h - 2)
    a = xs - x0
    b = ys - y0
    if img.ndim == 3:
        a = a[..., None]
        b = b[..., None]
    im = img.astype(np.float64)
    f00 = im[y0, x0]
    f10 = im[y0, x0 + 1]
    f01 = im[y0 + 1, x0]
    f11 = im[y0 + 1, x0 + 1]
    out = (1 - a) * (1 - b) * f00 + a * (1 - b) * f10 + (1 - a) * b * f01 + a * b * f11
    out[~inside] = fill
    return out


def inverse_warp(photo, H, out_size, interpolation: str = "bilinear", fill=0.0):
    """Bangun citra hasil ``out_size = (lebar, tinggi)``.

    Dari rumus ke algoritma:  untuk SETIAP piksel hasil (u, v)
        (1) q = H [u, v, 1]^T ;  x = q1/q3 ,  y = q2/q3        (rumus H1, vektorisasi numpy)
        (2) hasil(u, v) = interpolasi(foto, x, y)              (bilinear / nearest)
    Dikerjakan sekaligus untuk seluruh grid ``meshgrid`` -- tanpa loop piksel Python.

    Untuk setiap piksel hasil (u, v): hitung (x, y) = H (u, v) pada foto, lalu ambil
    intensitas foto di (x, y) dengan interpolasi. Tidak ada "lubang" pada hasil
    karena setiap piksel hasil pasti terisi (itulah alasan memakai inverse warping).
    """
    out_w, out_h = out_size
    u, v = np.meshgrid(np.arange(out_w, dtype=np.float64),
                       np.arange(out_h, dtype=np.float64))
    den = H[2, 0] * u + H[2, 1] * v + H[2, 2]
    x = (H[0, 0] * u + H[0, 1] * v + H[0, 2]) / den
    y = (H[1, 0] * u + H[1, 1] * v + H[1, 2]) / den
    if interpolation == "bilinear":
        out = sample_bilinear(photo, x, y, fill)
    elif interpolation == "nearest":
        out = sample_nearest(photo, x, y, fill)
    else:
        raise ValueError("interpolation harus 'bilinear' atau 'nearest'")
    return out
