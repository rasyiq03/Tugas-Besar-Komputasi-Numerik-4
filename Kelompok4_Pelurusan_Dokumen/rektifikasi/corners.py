"""Deteksi otomatis 4 sudut dokumen (sederhana, ditulis dari dasar).

Alur:  jarak warna terhadap latar -> ambang Otsu -> komponen terhubung terbesar
       -> 4 titik ekstrem.
Asumsi: latar relatif seragam (warna latar diperkirakan dari median pita tepi foto),
        dokumen tidak menyentuh tepi foto dan merupakan objek terbesar.
Bila asumsi gagal, pengguna dapat memberikan sudut secara manual (lihat cli.py).
"""

from __future__ import annotations

from collections import deque

import numpy as np


def to_gray(img):
    """RGB -> keabuan (bobot ITU-R BT.601); citra keabuan dikembalikan apa adanya."""
    img = np.asarray(img, dtype=np.float64)
    if img.ndim == 2:
        return img
    return 0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]


def otsu_threshold(gray) -> float:
    """Ambang Otsu (1979): memaksimalkan variansi antar-kelas dari histogram 256 tingkat."""
    g = np.clip(np.rint(gray), 0, 255).astype(np.int64)
    hist = np.bincount(g.ravel(), minlength=256).astype(np.float64)
    p = hist / hist.sum()
    omega = np.cumsum(p)                      # peluang kelas gelap
    mu = np.cumsum(p * np.arange(256))        # rerata kumulatif
    mu_t = mu[-1]
    denom = omega * (1.0 - omega)
    denom[denom == 0] = np.nan
    sigma_b2 = (mu_t * omega - mu) ** 2 / denom
    return float(np.nanargmax(sigma_b2))


def foreground_mask(img, border: float = 0.03, k: float = 5.0):
    """Mask objek latar-depan: piksel yang warnanya jauh dari warna latar.

    Warna latar = median piksel pada pita tepi (lebar ``border`` x ukuran foto).
    Ambang = ``k`` x persentil-99 jarak warna piksel tepi terhadap warna latar itu,
    yakni "seberapa jauh dari latar sampai pasti bukan latar". Berbeda dengan ambang
    kecerahan/Otsu biasa, cara ini tetap benar walau kop dokumen berwarna gelap.
    """
    im = np.asarray(img, dtype=np.float64)
    if im.ndim == 2:
        im = im[..., None]
    h, w = im.shape[:2]
    bw = max(2, int(border * min(h, w)))
    strip = np.concatenate([im[:bw].reshape(-1, im.shape[2]), im[-bw:].reshape(-1, im.shape[2]),
                            im[:, :bw].reshape(-1, im.shape[2]), im[:, -bw:].reshape(-1, im.shape[2])])
    bg = np.median(strip, axis=0)
    dist = np.sqrt(np.sum((im - bg) ** 2, axis=2))
    strip_dist = np.sqrt(np.sum((strip - bg) ** 2, axis=1))
    thr = max(k * float(np.percentile(strip_dist, 99)), 20.0)
    return dist > thr


def largest_component(mask):
    """Komponen terhubung-4 terbesar pada mask boolean (BFS, tanpa pustaka label)."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    best = None
    flat = mask.ravel()
    seen_flat = seen.ravel()
    for start in np.flatnonzero(flat):
        if seen_flat[start]:
            continue
        comp = [start]
        seen_flat[start] = True
        dq = deque([start])
        while dq:
            c = dq.popleft()
            r, col = divmod(c, w)
            for nr, nc in ((r - 1, col), (r + 1, col), (r, col - 1), (r, col + 1)):
                if 0 <= nr < h and 0 <= nc < w:
                    n = nr * w + nc
                    if flat[n] and not seen_flat[n]:
                        seen_flat[n] = True
                        comp.append(n)
                        dq.append(n)
        if best is None or len(comp) > len(best):
            best = comp
    out = np.zeros(h * w, dtype=bool)
    if best is not None:
        out[np.asarray(best)] = True
    return out.reshape(h, w)


def order_corners(pts):
    """Urutkan 4 titik: kiri-atas, kanan-atas, kanan-bawah, kiri-bawah."""
    pts = np.asarray(pts, dtype=float)
    s = pts.sum(axis=1)
    d = pts[:, 0] - pts[:, 1]
    return np.array([pts[np.argmin(s)], pts[np.argmax(d)],
                     pts[np.argmax(s)], pts[np.argmin(d)]])


def find_document_corners(img, work_size: int = 320):
    """Cari 4 sudut dokumen pada foto. Mengembalikan array 4x2 (x, y) TL,TR,BR,BL.

    Komponen terhubung dihitung pada citra yang diperkecil (cepat), lalu diperluas
    kembali dan di-AND-kan dengan mask beresolusi penuh agar koordinat tetap presisi.
    """
    mask_full = foreground_mask(img)
    h, w = mask_full.shape
    f = max(1, int(np.ceil(max(h, w) / work_size)))
    small = mask_full[: h - h % f, : w - w % f].reshape(h // f, f, w // f, f).mean(axis=(1, 3)) > 0.5
    comp = largest_component(small)
    comp_full = np.zeros_like(mask_full)
    comp_full[: h - h % f, : w - w % f] = np.kron(comp, np.ones((f, f), dtype=bool))
    comp_full &= mask_full
    ys, xs = np.nonzero(comp_full)
    if len(xs) < 100:
        raise RuntimeError("dokumen tidak ditemukan; berikan sudut secara manual")
    pts = np.stack([xs, ys], axis=1).astype(float)
    s = pts.sum(axis=1)
    d = pts[:, 0] - pts[:, 1]
    return np.array([pts[np.argmin(s)], pts[np.argmax(d)],
                     pts[np.argmax(s)], pts[np.argmin(d)]])


def estimate_output_size(corners, aspect: float | None = None):
    """Perkirakan ukuran citra hasil (lebar, tinggi) dari panjang sisi pada foto.

    Lebar = maks(sisi atas, sisi bawah), tinggi = maks(sisi kiri, sisi kanan).
    Bila ``aspect`` (lebar/tinggi nyata dokumen, mis. A4 = 210/297) diberikan,
    tinggi dihitung dari lebar -- aspek rasio asli tidak dapat dipulihkan dari
    4 titik saja tanpa asumsi kamera, jadi ini diberikan pengguna.
    """
    c = np.asarray(corners, dtype=float)
    top = np.linalg.norm(c[1] - c[0])
    bottom = np.linalg.norm(c[2] - c[3])
    left = np.linalg.norm(c[3] - c[0])
    right = np.linalg.norm(c[2] - c[1])
    w = max(top, bottom)
    h = max(left, right)
    if aspect is not None:
        h = w / aspect
    return int(round(w)), int(round(h))
