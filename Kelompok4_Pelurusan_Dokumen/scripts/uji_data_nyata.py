"""Pengujian 2: foto asli dokumen (14 foto buku nyata, tanpa ground truth).

    python scripts/uji_data_nyata.py            # semua foto
    python scripts/uji_data_nyata.py sampul_5   # sebagian (cocok sebagian nama)

Foto asli tidak memiliki scan datar pasangan, sehingga hasilnya TIDAK diberi
PSNR/MSE. Penilaian kualitas hasil dilakukan tim secara visual memakai
`hasil/lembar_penilaian_tim.csv`. Skrip ini hanya menghasilkan:

  * citra hasil lurus      -> hasil/nyata/<nama>_lurus.jpg
  * gambar foto+hasil      -> hasil/gambar/nyata/fig_<nama>.jpg
  * lembar ringkas         -> hasil/gambar/fig_nyata_sampul.png, fig_nyata_halaman.png
  * diagnostik numerik     -> hasil/hasil_data_nyata.json
  * lembar penilaian kosong-> hasil/lembar_penilaian_tim.csv

Sudut (TL, TR, BR, BL) ditandai manual karena deteksi otomatis (latar seragam)
gagal pada seluruh foto nyata; hal ini dicatat sebagai temuan, bukan disembunyikan.
Diagnostik numerik yang dihitung (semuanya tanpa ground truth):
  residual SPL, kondisi A (dengan/tanpa Hartley), kesesuaian LU vs Gauss vs
  cv2.getPerspectiveTransform (hanya pembanding), skala resolusi lokal, dan
  sensitivitas hasil terhadap galat penandaan sudut (Monte Carlo).
"""

from __future__ import annotations

import csv
import json
import os
import sys
import time

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from rektifikasi import linsolve as ls  # noqa: E402
from rektifikasi.corners import find_document_corners  # noqa: E402
from rektifikasi.homography import (_similarity_normalizer, apply_homography,  # noqa: E402
                                    build_system, solve_homography, validate_corners)
from rektifikasi.warp import inverse_warp  # noqa: E402

DATA = os.path.join(ROOT, "data")
OUT_IMG = os.path.join(ROOT, "hasil", "nyata")
OUT_FIG = os.path.join(ROOT, "hasil", "gambar", "nyata")
OUT_SHEET = os.path.join(ROOT, "hasil", "gambar")
RESULT = os.path.join(ROOT, "hasil", "hasil_data_nyata.json")
SHEET_CSV = os.path.join(ROOT, "hasil", "lembar_penilaian_tim.csv")

OUT_H = 1100            # tinggi citra hasil (piksel); lebar = OUT_H x rasio
SIGMA_PX = 2.0          # simpangan baku galat penandaan sudut pada uji sensitivitas
N_TRIALS = 200
SEED = 20261219

# (kunci, berkas, kelompok, label kemiringan, rasio lebar/tinggi, sudut TL,TR,BR,BL (x,y) piksel foto)
# Rasio adalah ASUMSI pengguna (empat titik tidak cukup untuk memulihkannya); sampul ditetapkan
# 0,68 dari foto paling tegak (sampul_1); halaman diatur agar bentuk huruf/angka tidak melar.
PHOTOS = [
    ("sampul_1", "foto_sampul_1_tilt_kecil", "sampul", "kecil", 0.68,
     [(97, 108), (848, 82), (888, 1235), (95, 1225)]),
    ("sampul_2", "foto_sampul_2_tilt_sedang", "sampul", "sedang", 0.68,
     [(157, 250), (590, 37), (960, 690), (492, 945)]),
    ("sampul_3", "foto_sampul_3_tilt_sedang_vinyet", "sampul", "sedang", 0.68,
     [(117, 150), (966, 178), (805, 897), (237, 893)]),
    ("sampul_4", "foto_sampul_4_tilt_besar_punggung", "sampul", "besar", 0.68,
     [(252, 100), (803, 333), (900, 1385), (268, 1535)]),
    ("sampul_5", "foto_sampul_5_tilt_besar", "sampul", "besar", 0.68,
     [(267, 138), (797, 107), (925, 856), (135, 829)]),
    ("sampul_6", "foto_sampul_6_tilt_besar_sudut_rendah", "sampul", "besar", 0.68,
     [(303, 70), (800, 42), (950, 548), (160, 572)]),
    ("sampul_7", "foto_sampul_7_tilt_sangat_besar", "sampul", "sangat besar", 0.68,
     [(120, 468), (750, 55), (832, 1757), (85, 1655)]),
    ("sampul_8", "foto_sampul_8_tilt_ekstrem", "sampul", "ekstrem", 0.68,
     [(98, 495), (598, 58), (651, 1822), (65, 1700)]),
    ("halaman_1", "foto_halaman382_1_tilt_kecil_bayangan", "halaman", "kecil", 0.62,
     [(60, 30), (470, 12), (472, 676), (92, 676)]),
    ("halaman_2", "foto_halaman382_2_tilt_sedang_atas_mepe", "halaman", "sedang", 0.60,
     [(105, 5), (465, 100), (520, 760), (100, 865)]),
    ("halaman_3", "foto_halaman382_3_tilt_sedang", "halaman", "sedang", 0.62,
     [(60, 95), (470, 0), (500, 790), (45, 780)]),
    ("halaman_4", "foto_halaman382_4_tilt_besar", "halaman", "besar", 0.62,
     [(75, 108), (335, 10), (510, 552), (112, 608)]),
    ("halaman_5", "foto_halaman382_5_tilt_besar_resolusi_tinggi", "halaman", "besar", 0.62,
     [(510, 45), (1040, 320), (700, 1275), (60, 935)]),
    ("halaman_6", "foto_halaman382_6_tilt_ekstrem", "halaman", "ekstrem", 0.62,
     [(240, 285), (935, 265), (1058, 1470), (35, 1425)]),
]

GROUP_TITLE = {"sampul": "Sampul buku", "halaman": "Halaman 382 (teks dan rumus)"}


# ----------------------------------------------------------------------------- numerik
def edge_lengths(c):
    c = np.asarray(c, dtype=float)
    top, right = np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[2] - c[1])
    bottom, left = np.linalg.norm(c[2] - c[3]), np.linalg.norm(c[3] - c[0])
    return top, right, bottom, left


def edge_ratio(c):
    """Rasio sisi berhadapan terbesar (>= 1): 1 = sisi berhadapan sama panjang."""
    top, right, bottom, left = edge_lengths(c)
    return float(max(max(top, bottom) / min(top, bottom), max(left, right) / min(left, right)))


def depth_ratio(H, target):
    """Rasio jarak-ke-kamera sudut terjauh / terdekat. Penyebut homografi w = h31 u + h32 v + h33
    sebanding dengan kedalaman titik (H ~ K[r1 r2 t]), sehingga max(w)/min(w) adalah ukuran
    kemiringan yang tidak bergantung pada putaran dalam bidang foto. 1 = bidang sejajar sensor."""
    w = [H[2, 0] * u + H[2, 1] * v + H[2, 2] for u, v in np.asarray(target, dtype=float)]
    return float(max(w) / min(w))


def local_scale(H, pts, eps=0.5):
    """sqrt|det J| dari pemetaan (u,v)->(x,y) di titik pts: piksel foto per piksel hasil.
    < 1 berarti hasil di daerah itu 'diperbesar' (detail tidak bertambah, tampak buram)."""
    out = []
    for p in pts:
        p = np.asarray(p, dtype=float)
        f = lambda q: apply_homography(H, q)[0]
        du = (f(p + [eps, 0]) - f(p - [eps, 0])) / (2 * eps)
        dv = (f(p + [0, eps]) - f(p - [0, eps])) / (2 * eps)
        out.append(float(np.sqrt(abs(du[0] * dv[1] - du[1] * dv[0]))))
    return out


def sensitivity(target, photo, sigma=SIGMA_PX, trials=N_TRIALS, seed=SEED):
    """Monte Carlo galat penandaan sudut: simpangkan 4 sudut foto dengan derau N(0,sigma^2) lalu
    ukur pergeseran posisi sampel (piksel foto) pada grid titik hasil. Mengembalikan
    (RMS pergeseran, pergeseran maksimum rata-rata) dalam piksel foto."""
    rng = np.random.default_rng(seed)
    w, h = target[2]
    gu, gv = np.meshgrid(np.linspace(0, w, 12), np.linspace(0, h, 12))
    grid = np.stack([gu.ravel(), gv.ravel()], axis=1)
    H0, _ = solve_homography(target, photo, method="lu", normalize=True)
    base = apply_homography(H0, grid)
    rms, mx = [], []
    for _ in range(trials):
        noisy = np.asarray(photo, dtype=float) + rng.normal(0.0, sigma, (4, 2))
        try:
            Hn, _ = solve_homography(target, noisy, method="lu", normalize=True)
        except (ArithmeticError, ValueError):
            continue
        d = np.linalg.norm(apply_homography(Hn, grid) - base, axis=1)
        rms.append(float(np.sqrt(np.mean(d ** 2))))
        mx.append(float(d.max()))
    return float(np.mean(rms)), float(np.mean(mx))


def process(key, fname, group, tilt, aspect, corners):
    path = os.path.join(DATA, fname + ".jpg")
    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(path)
    photo = bgr[..., ::-1].copy()
    ph, pw = photo.shape[:2]
    P = np.array(corners, dtype=float)
    validate_corners(P)
    out_w, out_h = int(round(OUT_H * aspect)), OUT_H
    T = np.array([[0, 0], [out_w - 1, 0], [out_w - 1, out_h - 1], [0, out_h - 1]], dtype=float)

    t0 = time.perf_counter()
    H, info = solve_homography(T, P, method="lu", normalize=True)
    solve_s = time.perf_counter() - t0
    Hg, _ = solve_homography(T, P, method="gauss", normalize=True)
    cond_raw = ls.cond1(build_system(T, P)[0])
    # kondisi A pada koordinat ternormalisasi (Hartley): susun ulang sistem ternormalisasi
    Tt, _ = _similarity_normalizer(T)
    Tp, _ = _similarity_normalizer(P)
    Tn = (Tt @ np.vstack([T.T, np.ones(4)]))[:2].T
    Pn = (Tp @ np.vstack([P.T, np.ones(4)]))[:2].T
    cond_norm = ls.cond1(build_system(Tn, Pn)[0])

    # pembanding mandiri (hanya validasi): OpenCV
    H_cv = cv2.getPerspectiveTransform(T.astype(np.float32), P.astype(np.float32)).astype(float)
    H_cv /= H_cv[2, 2]
    rel_vs_cv = float(np.max(np.abs(H - H_cv) / (np.abs(H_cv) + 1e-12)))
    diff_lu_gauss = float(np.max(np.abs(H - Hg)))

    t0 = time.perf_counter()
    rect = inverse_warp(photo, H, (out_w, out_h), "bilinear")
    warp_s = time.perf_counter() - t0
    rect_u8 = np.clip(np.rint(rect), 0, 255).astype(np.uint8)
    os.makedirs(OUT_IMG, exist_ok=True)
    cv2.imwrite(os.path.join(OUT_IMG, f"{fname}_lurus.jpg"), rect_u8[..., ::-1],
                [cv2.IMWRITE_JPEG_QUALITY, 93])

    try:
        find_document_corners(photo)
        auto = "berhasil"
    except (RuntimeError, ValueError):
        auto = "gagal"

    s_corner = local_scale(H, T)
    rms, mx = sensitivity(T, P)
    top, right, bottom, left = edge_lengths(P)
    rec = {
        "key": key, "file": fname + ".jpg", "kelompok": group, "kemiringan_label": tilt,
        "foto_px": [pw, ph], "sudut_tl_tr_br_bl_px": P.tolist(),
        "rasio_hasil_asumsi": aspect, "hasil_px": [out_w, out_h],
        "panjang_sisi_px": {"atas": top, "kanan": right, "bawah": bottom, "kiri": left},
        "rasio_kedalaman": depth_ratio(H, T), "rasio_sisi_terbesar": edge_ratio(P),
        "residual_l2": float(info["residual"]),
        "cond1_A_tanpa_normalisasi": float(cond_raw), "cond1_A_hartley": float(cond_norm),
        "selisih_maks_H_LU_vs_Gauss": diff_lu_gauss,
        "selisih_rel_maks_H_vs_opencv": rel_vs_cv,
        "waktu_solve_ms": solve_s * 1e3, "waktu_warp_s": warp_s,
        "skala_lokal_di_sudut_hasil_foto_px_per_hasil_px": s_corner,
        "skala_min": min(s_corner), "skala_maks": max(s_corner),
        "deteksi_otomatis": auto,
        "sensitivitas_sigma_px": SIGMA_PX,
        "pergeseran_rms_px_foto": rms, "pergeseran_maks_rata2_px_foto": mx,
        "amplifikasi_rms": rms / SIGMA_PX,
    }
    return rec, photo, rect_u8, P


# ----------------------------------------------------------------------------- gambar
def fig_pair(rec, photo, rect_u8, P):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 5.4), facecolor="white",
                             gridspec_kw={"width_ratios": [photo.shape[1] / photo.shape[0], rect_u8.shape[1] / rect_u8.shape[0]]})
    closed = np.vstack([P, P[0]])
    axes[0].imshow(photo)
    axes[0].plot(closed[:, 0], closed[:, 1], color="#e63946", lw=1.8)
    axes[0].scatter(P[:, 0], P[:, 1], c="#ffd166", edgecolors="#e63946", s=28, zorder=3)
    for lab, (x, y) in zip(("TL", "TR", "BR", "BL"), P):
        axes[0].annotate(lab, (x, y), color="#ffd166", fontsize=7.5, fontweight="bold",
                         xytext=(5, -5), textcoords="offset points")
    axes[0].set_title(f"Foto asli ({rec['foto_px'][0]}×{rec['foto_px'][1]} px) dengan empat sudut", fontsize=9.5)
    axes[1].imshow(rect_u8)
    axes[1].set_title(f"Hasil pelurusan LU + bilinear ({rec['hasil_px'][0]}×{rec['hasil_px'][1]} px)", fontsize=9.5)
    for ax in axes:
        ax.axis("off")
    fig.suptitle(f"{GROUP_TITLE[rec['kelompok']]} · kemiringan {rec['kemiringan_label']} · {rec['file']}",
                 fontsize=10.5, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    os.makedirs(OUT_FIG, exist_ok=True)
    fig.savefig(os.path.join(OUT_FIG, f"fig_{rec['file'][:-4]}.jpg"), dpi=120,
                pil_kwargs={"quality": 88}, bbox_inches="tight")
    plt.close(fig)


def fig_sheet(group, recs, rects):
    sel = [(r, im) for r, im in zip(recs, rects) if r["kelompok"] == group]
    ncol = 4 if group == "sampul" else 3
    nrow = int(np.ceil(len(sel) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(ncol * 2.9, nrow * 5.0), facecolor="white")
    axes = np.atleast_2d(axes)
    for ax in axes.ravel():
        ax.axis("off")
    for ax, (r, im) in zip(axes.ravel(), sel):
        ax.imshow(im)
        ax.set_title(f"{r['key'].replace('_', ' ')}: {r['kemiringan_label']}\njarak jauh/dekat = {r['rasio_kedalaman']:.2f}",
                     fontsize=9.5)
    fig.suptitle(f"Hasil pelurusan foto asli: {GROUP_TITLE[group].lower()}", fontsize=12, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.5)
    fig.savefig(os.path.join(OUT_SHEET, f"fig_nyata_{group}.png"), dpi=130, bbox_inches="tight")
    plt.close(fig)


def write_scoring_sheet(recs):
    cols = ["foto", "kelompok", "kemiringan", "kelurusan_tepi_1-5", "keterbacaan_isi_1-5",
            "distorsi_regangan_1-5", "kebersihan_artefak_1-5", "catatan_tim"]
    with open(SHEET_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in recs:
            w.writerow([r["file"], r["kelompok"], r["kemiringan_label"], "", "", "", "", ""])


def main():
    wanted = [a.lower() for a in sys.argv[1:]]
    recs, rects = [], []
    for item in PHOTOS:
        if wanted and not any(w in item[0] or w in item[1] for w in wanted):
            continue
        rec, photo, rect_u8, P = process(*item)
        fig_pair(rec, photo, rect_u8, P)
        recs.append(rec)
        rects.append(rect_u8)
        print(f"{rec['key']:10s} kedalaman={rec['rasio_kedalaman']:.2f} res={rec['residual_l2']:.1e} "
              f"kappa={rec['cond1_A_tanpa_normalisasi']:.1e}->{rec['cond1_A_hartley']:.1f} "
              f"dH_cv={rec['selisih_rel_maks_H_vs_opencv']:.1e} amp={rec['amplifikasi_rms']:.2f} "
              f"skala={rec['skala_min']:.2f}-{rec['skala_maks']:.2f} warp={rec['waktu_warp_s']:.2f}s auto={rec['deteksi_otomatis']}")
    if not wanted:
        for g in ("sampul", "halaman"):
            fig_sheet(g, recs, rects)
        write_scoring_sheet(recs)
        data = {
            "catatan": "Foto asli tanpa scan datar/ground truth: tidak ada PSNR/MSE. Penilaian visual oleh tim "
                       "(hasil/lembar_penilaian_tim.csv). Rasio hasil adalah asumsi pengguna.",
            "pengujian": "Pengujian 2 - foto asli",
            "metode": "LU partial pivoting, normalisasi Hartley, interpolasi bilinear, sudut manual",
            "uji_sensitivitas": {"sigma_px": SIGMA_PX, "percobaan": N_TRIALS, "seed": SEED},
            "foto": recs,
        }
        with open(RESULT, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("tersimpan:", RESULT)


if __name__ == "__main__":
    main()
