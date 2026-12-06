"""Pembangkit data uji sintetis: dokumen "datar" + foto miring dengan kebenaran dasar (ground truth).

Hanya untuk MEMBUAT data uji (bukan bagian algoritma yang dinilai): memakai PIL untuk
menggambar teks dan OpenCV untuk memproyeksikan citra ke foto. Karena homografi sebenarnya
(H_gt) diketahui, hasil pelurusan dapat dibandingkan dengan dokumen asli secara kuantitatif.
"""

from __future__ import annotations

import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_DIRS = ["C:/Windows/Fonts", "/usr/share/fonts/truetype/dejavu", "/Library/Fonts"]


def _font(size, bold=False):
    names = (["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["arial.ttf", "DejaVuSans.ttf"])
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


LOREM = [
    "Komputasi numerik mempelajari cara menyelesaikan masalah matematika",
    "dengan operasi aritmetika dasar sehingga dapat dikerjakan komputer.",
    "Sistem persamaan linier muncul di hampir setiap cabang rekayasa,",
    "misalnya pada analisis rangkaian, struktur, dan pengolahan citra.",
    "Eliminasi Gauss mengubah matriks menjadi bentuk segitiga atas,",
    "sedangkan dekomposisi LU memfaktorkannya menjadi L dan U.",
    "Pemilihan pivot terbesar menjaga galat pembulatan tetap kecil.",
    "Foto dokumen yang diambil miring mengalami distorsi perspektif;",
    "transformasi proyektif memulihkan bentuk persegi panjang aslinya.",
]


def make_document(kind: str = "a4"):
    """Kembalikan citra dokumen RGB uint8 'sebelum difoto'. kind: a4 | struk | kartu."""
    if kind == "a4":
        w, h = 700, 990
    elif kind == "struk":
        w, h = 420, 980
    elif kind == "kartu":
        w, h = 856, 540
    else:
        raise ValueError(kind)
    im = Image.new("RGB", (w, h), (250, 249, 245))
    d = ImageDraw.Draw(im)
    ink = (25, 25, 30)

    def marker(cx, cy, r):                      # penanda sudut: membantu menilai kelurusan
        d.rectangle([cx - r, cy - r, cx + r, cy + r], outline=ink, width=3)
        d.rectangle([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], fill=ink)

    if kind == "a4":
        d.rectangle([0, 0, w, 110], fill=(30, 60, 120))
        d.text((40, 28), "LAPORAN UJI PELURUSAN", font=_font(34, True), fill=(255, 255, 255))
        d.text((40, 72), "Dokumen sintetis - Komputasi Numerik", font=_font(18), fill=(220, 230, 250))
        y = 150
        d.text((40, y), "1. Pendahuluan", font=_font(26, True), fill=ink)
        y += 48
        for i, line in enumerate(LOREM):
            d.text((40, y), line, font=_font(17), fill=ink)
            y += 26
        y += 20
        d.text((40, y), "2. Tabel Pengukuran", font=_font(26, True), fill=ink)
        y += 50
        x0, rows, cols = 40, 5, 4
        cw, rh = (w - 80) // cols, 38
        for r in range(rows + 1):
            d.line([x0, y + r * rh, x0 + cw * cols, y + r * rh], fill=ink, width=2)
        for c in range(cols + 1):
            d.line([x0 + c * cw, y, x0 + c * cw, y + rows * rh], fill=ink, width=2)
        heads = ["No", "Titik", "x (px)", "y (px)"]
        for c, t in enumerate(heads):
            d.text((x0 + c * cw + 10, y + 7), t, font=_font(18, True), fill=ink)
        for r in range(1, rows):
            for c, t in enumerate([str(r), f"P{r}", f"{120 + 87 * r}", f"{80 + 61 * r}"]):
                d.text((x0 + c * cw + 10, y + r * rh + 7), t, font=_font(18), fill=ink)
        y += rows * rh + 30
        # papan catur kecil + lingkaran konsentris: uji distorsi geometri
        s = 30
        for i in range(6):
            for j in range(6):
                if (i + j) % 2 == 0:
                    d.rectangle([40 + j * s, y + i * s, 40 + (j + 1) * s, y + (i + 1) * s], fill=ink)
        for r in range(15, 95, 15):
            cx, cy = 460, y + 90
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink, width=2)
        marker(34, 130, 14)
        marker(w - 34, 130, 14)
        marker(34, h - 34, 14)
        marker(w - 34, h - 34, 14)
    elif kind == "struk":
        d.text((w // 2 - 95, 24), "TOKO CONTOH", font=_font(34, True), fill=ink)
        d.text((w // 2 - 120, 70), "Jl. Contoh No. 1, Bandung", font=_font(18), fill=ink)
        d.line([20, 108, w - 20, 108], fill=ink, width=2)
        y = 128
        for i, (nm, hg) in enumerate([("Buku tulis A5", 12500), ("Pulpen gel 0.5", 7000),
                                       ("Kertas HVS A4", 54000), ("Map plastik", 3500),
                                       ("Penggaris 30cm", 6000), ("Stabilo kuning", 9000),
                                       ("Lem kertas", 4500), ("Penghapus", 2500)]):
            d.text((24, y), nm, font=_font(21), fill=ink)
            d.text((w - 150, y), f"{hg:>7,}".replace(",", "."), font=_font(21), fill=ink)
            y += 40
        d.line([20, y + 6, w - 20, y + 6], fill=ink, width=2)
        d.text((24, y + 20), "TOTAL", font=_font(26, True), fill=ink)
        d.text((w - 160, y + 20), "99.000", font=_font(26, True), fill=ink)
        y += 90
        for k in range(0, w - 80, 6):          # barcode
            wd = 2 + (k * 7 % 4)
            d.rectangle([40 + k, y, 40 + k + wd - 1, y + 90], fill=ink)
        d.text((w // 2 - 90, y + 105), "TERIMA KASIH", font=_font(24, True), fill=ink)
        marker(30, 30, 10)
        marker(w - 30, h - 30, 10)
    else:  # kartu
        d.rectangle([0, 0, w, 90], fill=(180, 30, 40))
        d.text((30, 22), "KARTU CONTOH - FIKTIF", font=_font(40, True), fill=(255, 255, 255))
        for i, (k, v) in enumerate([("NIK", "0000 0000 0000 0000"), ("Nama", "BUDI CONTOH"),
                                    ("Tempat/Tgl", "BANDUNG, 01-01-2000"),
                                    ("Alamat", "JL. CONTOH NO. 1")]):
            d.text((30, 130 + i * 62), f"{k:<11}:", font=_font(30, True), fill=ink)
            d.text((270, 130 + i * 62), v, font=_font(30), fill=ink)
        d.rectangle([w - 230, 120, w - 40, 370], outline=ink, width=3)
        d.ellipse([w - 185, 150, w - 85, 250], outline=ink, width=3)
        d.arc([w - 215, 250, w - 55, 400], 180, 360, fill=ink, width=3)
        marker(30, h - 30, 12)
        marker(w - 30, h - 30, 12)
        marker(w - 30, 112, 10)
    return np.array(im)


def camera_homography(doc_size, tilt_deg=35.0, yaw_deg=12.0, roll_deg=4.0,
                      photo_size=(3000, 2250), f=2800.0, width_m=0.21, fill=0.62):
    """Homografi sebenarnya H_gt: koordinat dokumen (u,v) -> koordinat foto (x,y).

    Model kamera lubang jarum: bidang dokumen diputar (tilt = condong ke belakang,
    yaw = menoleh, roll = memutar) kemudian diproyeksikan. Jarak kamera dipilih
    otomatis agar dokumen mengisi sekitar ``fill`` dari lebar/tinggi foto.
    """
    w, h = doc_size
    pw, ph = photo_size
    s = width_m / w                                             # meter per piksel dokumen
    M = np.array([[s, 0, -s * (w - 1) / 2], [0, s, -s * (h - 1) / 2], [0, 0, 1.0]])
    a, b, c = np.deg2rad([tilt_deg, yaw_deg, roll_deg])
    Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    R = Ry @ Rx @ Rz
    K = np.array([[f, 0, pw / 2], [0, f, ph / 2], [0, 0, 1.0]])
    corners = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype=float)
    d = 0.5
    for _ in range(80):                                         # cari jarak kamera yang pas
        Hm = K @ np.column_stack([R[:, 0], R[:, 1], [0, 0, d]]) @ M
        q = (Hm @ np.vstack([corners.T, np.ones(4)]))
        q = (q[:2] / q[2]).T
        ext = np.ptp(q, axis=0)
        ratio = max(ext[0] / pw, ext[1] / ph)
        if abs(ratio - fill) < 0.005:
            break
        d *= ratio / fill
    # geser agar dokumen berada di tengah foto
    shift = np.array([pw / 2, ph / 2]) - q.mean(axis=0)
    T = np.array([[1, 0, shift[0]], [0, 1, shift[1]], [0, 0, 1.0]])
    Hm = T @ Hm
    return Hm / Hm[2, 2]


def _background(size, seed):
    pw, ph = size
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    base = np.array([58, 42, 30], dtype=np.float32)                 # cokelat kayu gelap
    grain = np.sin(yy * 0.11 + 2.5 * np.sin(xx * 0.004)) * 4
    noise = cv2.GaussianBlur(rng.normal(0, 9, (ph, pw)).astype(np.float32), (0, 0), 4)
    bg = base[None, None, :] + (grain + noise)[..., None]
    return bg


def make_photo(doc, H_gt, photo_size=(3000, 2250), seed=0, noise_sigma=2.0, blur_sigma=0.8,
               light=0.0):
    """Proyeksikan dokumen ke foto + latar, bayangan, gradien cahaya, derau, dan blur."""
    pw, ph = photo_size
    bg = _background(photo_size, seed)
    warped = cv2.warpPerspective(doc, H_gt, (pw, ph), flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
    mask = cv2.warpPerspective(np.full(doc.shape[:2], 255, np.uint8), H_gt, (pw, ph),
                               flags=cv2.INTER_LINEAR).astype(np.float32) / 255.0
    # bayangan jatuh
    shadow = cv2.GaussianBlur(np.roll(np.roll(mask, 14, axis=0), 10, axis=1), (0, 0), 14)
    bg = bg * (1 - 0.55 * shadow)[..., None]
    # gradien pencahayaan di atas kertas (light=0 -> merata; dipakai agar PSNR terhadap dokumen asli bermakna)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    light = 1.0 - light * (0.65 * xx / pw + 0.35 * yy / ph)
    m3 = mask[..., None]
    photo = bg * (1 - m3) + warped * light[..., None] * m3
    rng = np.random.default_rng(seed + 1)
    photo = cv2.GaussianBlur(photo, (0, 0), blur_sigma)
    photo += rng.normal(0, noise_sigma, photo.shape).astype(np.float32)
    return np.clip(photo, 0, 255).astype(np.uint8)


def doc_corners(doc_size):
    """Koordinat piksel-pusat 4 sudut dokumen: TL, TR, BR, BL."""
    w, h = doc_size
    return np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype=float)


SCENES = {
    # nama: (jenis dokumen, tilt, yaw, roll, seed)
    "a4_tilt35": ("a4", 35.0, 12.0, 4.0, 1),
    "struk_tilt45": ("struk", 45.0, -10.0, -6.0, 2),
    "kartu_tilt30": ("kartu", 30.0, 15.0, 3.0, 3),
}


def build_scene(name, tilt=None, photo_size=(3000, 2250)):
    """Bangun satu skenario uji -> dict(doc, photo, H_gt, corners_photo, corners_doc)."""
    kind, t, yaw, roll, seed = SCENES[name]
    if tilt is not None:
        t = tilt
    doc = make_document(kind)
    h, w = doc.shape[:2]
    H_gt = camera_homography((w, h), t, yaw, roll, photo_size)
    photo = make_photo(doc, H_gt, photo_size, seed)
    cd = doc_corners((w, h))
    q = np.hstack([cd, np.ones((4, 1))]) @ H_gt.T
    return {"name": name, "doc": doc, "photo": photo, "H_gt": H_gt,
            "corners_doc": cd, "corners_photo": q[:, :2] / q[:, 2:3]}
