"""Antarmuka baris perintah: luruskan satu foto dokumen.

Contoh:
    python luruskan.py foto.jpg -o hasil.png                       # sudut otomatis
    python luruskan.py foto.jpg -o hasil.png --paper a4            # kunci rasio A4
    python luruskan.py foto.jpg -o hasil.png \
        --corners "430,240 1135,246 1074,981 563,934"              # sudut manual (TL TR BR BL)
"""

from __future__ import annotations

import argparse
import sys
import time

import cv2
import numpy as np

from .corners import estimate_output_size, find_document_corners, order_corners
from .homography import solve_homography, validate_corners
from .linsolve import SingularMatrixError
from .warp import inverse_warp

PAPER_ASPECT = {"a4": 210 / 297, "a5": 148 / 210, "letter": 215.9 / 279.4, "kartu": 85.6 / 53.98}


def parse_corners(text: str):
    pts = [tuple(float(v) for v in p.split(",")) for p in text.replace(";", " ").split()]
    if len(pts) != 4 or any(len(p) != 2 for p in pts):
        raise argparse.ArgumentTypeError('--corners butuh 4 titik "x,y", mis. "10,20 300,15 310,400 5,410"')
    return order_corners(np.array(pts))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pelurusan perspektif dokumen (Gauss / LU, from scratch)")
    ap.add_argument("input", help="foto dokumen miring")
    ap.add_argument("-o", "--output", default="hasil_lurus.png")
    ap.add_argument("--corners", type=parse_corners, help='4 sudut manual "x,y x,y x,y x,y"')
    ap.add_argument("--method", choices=["lu", "gauss"], default="lu", help="penyelesai SPL 8x8")
    ap.add_argument("--normalize", action="store_true", help="normalisasi koordinat (kondisi A lebih baik)")
    ap.add_argument("--interp", choices=["bilinear", "nearest"], default="bilinear")
    ap.add_argument("--size", help="ukuran hasil LxT, mis. 1240x1754")
    ap.add_argument("--paper", choices=sorted(PAPER_ASPECT), help="kunci rasio kertas")
    args = ap.parse_args(argv)

    bgr = cv2.imread(args.input, cv2.IMREAD_COLOR)
    if bgr is None:
        print(f"gagal membaca {args.input}", file=sys.stderr)
        return 2
    photo = bgr[..., ::-1].copy()                      # BGR -> RGB

    corners = args.corners if args.corners is not None else find_document_corners(photo)
    if args.size:
        out_w, out_h = (int(v) for v in args.size.lower().split("x"))
    else:
        out_w, out_h = estimate_output_size(corners, PAPER_ASPECT.get(args.paper))
    try:
        validate_corners(corners)
    except ValueError as e:
        print(f"sudut tidak valid: {e}", file=sys.stderr)
        return 3
    target = np.array([[0, 0], [out_w - 1, 0], [out_w - 1, out_h - 1], [0, out_h - 1]], dtype=float)

    try:
        H, info = solve_homography(target, corners, method=args.method, normalize=args.normalize)
    except SingularMatrixError as e:
        print(f"SPL singular: {e}\nPeriksa apakah 3 sudut berada pada satu garis.", file=sys.stderr)
        return 3
    t0 = time.perf_counter()
    out = inverse_warp(photo, H, (out_w, out_h), args.interp)
    dt = time.perf_counter() - t0

    cv2.imwrite(args.output, np.clip(np.rint(out), 0, 255).astype(np.uint8)[..., ::-1])
    print(f"sudut (x,y): {np.round(corners, 1).tolist()}")
    print(f"ukuran hasil: {out_w}x{out_h} | metode: {args.method} | ||Ah-b||_2 = {info['residual']:.2e}"
          f" | warp {dt:.2f} s")
    print(f"tersimpan: {args.output}")
    return 0
