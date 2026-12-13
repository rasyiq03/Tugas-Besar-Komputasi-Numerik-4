"""Server lokal untuk halaman web demo.

    python web/server.py                 # buka http://127.0.0.1:8000
    python web/server.py --port 9000 --no-browser

SEMUA perhitungan (SPL homografi 8x8, Eliminasi Gauss, Dekomposisi LU, Hartley, inverse warping,
deteksi sudut, PSNR, uji) dikerjakan oleh paket Python ``rektifikasi``. ``index.html`` hanya
menampilkan hasil dan meneruskan pilihan pengguna ke server ini lewat HTTP/JSON, sehingga
angka yang tampil di halaman SAMA dengan angka yang dihasilkan program Python.

Hanya pustaka standar + numpy/opencv (yang sudah dipakai paket). Server mendengarkan 127.0.0.1 saja.
"""

from __future__ import annotations

import argparse
import base64
import glob
import json
import math
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from rektifikasi import linsolve as ls  # noqa: E402
from rektifikasi.cli import PAPER_ASPECT  # noqa: E402
from rektifikasi.corners import estimate_output_size, find_document_corners  # noqa: E402
from rektifikasi.homography import (METHODS, _similarity_normalizer, apply_homography,  # noqa: E402
                                    build_system, solve_homography, validate_corners)
from rektifikasi.metrics import psnr  # noqa: E402
from rektifikasi.warp import inverse_warp  # noqa: E402

DATA = os.path.join(ROOT, "data")
WEB = os.path.join(ROOT, "web")
MAX_UPLOAD_BYTES = 40 * 1024 * 1024
MAX_UPLOAD_SIDE = 3000
MAX_OUT_PIXELS = 6_000_000
INTERPS = ("bilinear", "nearest")


# ----------------------------------------------------------------------------
# Utilitas
# ----------------------------------------------------------------------------
def clean(o):
    """Ubah hasil numpy menjadi struktur yang aman untuk JSON (NaN/inf -> null)."""
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, (np.floating, float)):
        v = float(o)
        return v if math.isfinite(v) else None
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    return o


def read_image(path_or_bytes):
    """Baca gambar -> array RGB uint8 (None bila gagal)."""
    if isinstance(path_or_bytes, (bytes, bytearray)):
        buf = np.frombuffer(path_or_bytes, dtype=np.uint8)
    else:
        buf = np.fromfile(path_or_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    return None if bgr is None else bgr[..., ::-1].copy()


def to_u8(img):
    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


def data_url(rgb, fmt="png"):
    bgr = np.ascontiguousarray(rgb[..., ::-1])
    if fmt == "png":
        ok, buf = cv2.imencode(".png", bgr, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        mime = "image/png"
    else:
        ok, buf = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 82])
        mime = "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(buf.tobytes()).decode("ascii")


class Fail(Exception):
    """Kegagalan yang wajar (masukan tidak valid / SPL singular): dikirim sebagai ok=false."""

    def __init__(self, title, message="", explain=""):
        super().__init__(title)
        self.title, self.message, self.explain = title, message, explain


# ----------------------------------------------------------------------------
# Katalog foto contoh (diambil dari data/ dan hasil/hasil_data_nyata.json)
# ----------------------------------------------------------------------------
def _label_nyata(stem):
    m = re.match(r"foto_(sampul|halaman382)_(\d+)_(.*)", stem)
    kind = "Sampul" if m.group(1) == "sampul" else "Halaman 382"
    return f"{kind} {m.group(2)} · " + m.group(3).replace("_", " ")


def _label_sintetis(scene):
    kind, tilt = re.match(r"([a-z0-9]+)_tilt(\d+)", scene).groups()
    return {"a4": "Dokumen A4", "struk": "Struk", "kartu": "Kartu (fiktif)"}[kind] + f" · tilt {tilt}°"


def build_catalog():
    with open(os.path.join(ROOT, "hasil", "hasil_data_nyata.json"), encoding="utf8") as f:
        saved = {r["file"]: r for r in json.load(f)["foto"]}
    items = {}
    for path in sorted(glob.glob(os.path.join(DATA, "foto_*.jpg"))):
        fn = os.path.basename(path)
        stem = fn[:-4]
        h, w = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR).shape[:2]
        if fn in saved:
            rec = saved[fn]
            items[stem[5:]] = {"id": stem[5:], "group": "Foto asli", "kind": "nyata", "label": _label_nyata(stem),
                               "w": w, "h": h, "path": path, "corners": rec["sudut_tl_tr_br_bl_px"],
                               "aspect": rec["rasio_hasil_asumsi"]}
        else:
            scene = stem[5:]
            doc_path = os.path.join(DATA, f"dokumen_asli_{scene}.png")
            dh, dw = cv2.imdecode(np.fromfile(doc_path, dtype=np.uint8), cv2.IMREAD_COLOR).shape[:2]
            H = np.load(os.path.join(DATA, f"H_gt_{scene}.npy"))
            cd = np.array([[0, 0], [dw - 1, 0], [dw - 1, dh - 1], [0, dh - 1]], float)
            items[scene] = {"id": scene, "group": "Sintetis (ada ground truth)", "kind": "sintetis",
                            "label": _label_sintetis(scene), "w": w, "h": h, "path": path,
                            "corners": apply_homography(H, cd).round(3).tolist(),
                            "doc": {"w": dw, "h": dh, "path": doc_path}}
    return items


CATALOG: dict = {}
_cache: dict = {}
_uploads: dict = {}
_lock = threading.Lock()


def photo_of(pid):
    """Foto RGB dan metadata contoh (None untuk foto unggahan)."""
    if pid in CATALOG:
        s = CATALOG[pid]
        with _lock:
            if ("photo", pid) not in _cache:
                _cache[("photo", pid)] = read_image(s["path"])
        return _cache[("photo", pid)], s
    if pid in _uploads:
        return _uploads[pid]["rgb"], None
    raise Fail("Foto tidak ditemukan", "Muat ulang halaman lalu pilih foto lagi.")


def doc_of(s):
    if not s or "doc" not in s:
        return None
    with _lock:
        if ("doc", s["id"]) not in _cache:
            _cache[("doc", s["id"])] = read_image(s["doc"]["path"])
    return _cache[("doc", s["id"])]


def sample_list():
    out = []
    for s in sorted(CATALOG.values(), key=lambda r: (r["kind"] != "sintetis", r["id"])):
        d = {k: v for k, v in s.items() if k not in ("path", "doc")}
        if "doc" in s:
            d["doc"] = {"w": s["doc"]["w"], "h": s["doc"]["h"]}
        out.append(d)
    return out


# ----------------------------------------------------------------------------
# Parameter, ukuran hasil, SPL
# ----------------------------------------------------------------------------
def parse_params(p):
    method = p.get("method", "lu")
    if method not in METHODS:
        raise Fail("Metode tidak dikenal", f"pilih salah satu dari {METHODS}")
    interp = p.get("interp", "bilinear")
    if interp not in INTERPS:
        raise Fail("Interpolasi tidak dikenal", f"pilih salah satu dari {INTERPS}")
    try:
        corners = np.array(p["corners"], dtype=float).reshape(4, 2)
    except (KeyError, ValueError, TypeError):
        raise Fail("Sudut tidak valid", "butuh 4 titik (x, y)")
    if not np.all(np.isfinite(corners)):
        raise Fail("Sudut tidak valid", "koordinat harus berupa bilangan")
    return method, bool(p.get("normalize", False)), interp, corners


def output_size(p, corners, sample):
    ratio = p.get("ratio", "side")
    out_h = int(min(4000, max(100, float(p.get("out_h", 1000) or 1000))))
    if ratio == "doc" and sample and "doc" in sample:
        return sample["doc"]["w"], sample["doc"]["h"]
    if ratio == "sample" and sample and "aspect" in sample:
        aspect = float(sample["aspect"])
    elif ratio == "custom":
        aspect = min(10.0, max(0.1, float(p.get("custom") or 0.7)))
    elif ratio in PAPER_ASPECT:
        aspect = PAPER_ASPECT[ratio]
    else:
        w, h = estimate_output_size(corners)
        aspect = w / h
    return int(round(out_h * aspect)), out_h


def rect_target(w, h):
    return np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype=float)


def cond_pair(target, P):
    """kappa_1(A) tanpa dan dengan normalisasi Hartley."""
    raw = ls.cond1(build_system(target, P)[0])
    Tt, _ = _similarity_normalizer(target)
    Tp, _ = _similarity_normalizer(P)
    tn = (Tt @ np.vstack([target.T, np.ones(4)]))[:2].T
    pn = (Tp @ np.vstack([P.T, np.ones(4)]))[:2].T
    return raw, ls.cond1(build_system(tn, pn)[0])


def solve_or_fail(target, corners, method, normalize):
    try:
        return solve_homography(target, corners, method=method, normalize=normalize)
    except ls.SingularMatrixError as e:
        naive = method.endswith("naive")
        raise Fail(f"SPL singular: {e}",
                   explain=("Inilah alasan pivoting wajib. Pada penataan baris baku, sudut pertama citra hasil adalah "
                            "(u, v) = (0, 0) sehingga elemen diagonal pertama bernilai 0 (pada normalisasi Hartley "
                            "kegagalan bergeser ke pivot berikutnya). Pilih metode berpivoting.") if naive
                   else "Periksa apakah tiga sudut berada pada satu garis.")


def prepare(p):
    """Gabungan: foto, sudut tervalidasi, ukuran hasil dan titik target."""
    photo, sample = photo_of(p.get("id"))
    method, normalize, interp, corners = parse_params(p)
    try:
        validate_corners(corners)
    except ValueError as e:
        raise Fail("Sudut tidak valid", str(e))
    ow, oh = output_size(p, corners, sample)
    if p.get("quick") and oh > 400:
        s = 400.0 / oh
        ow, oh = max(8, int(round(ow * s))), 400
    if ow < 8 or oh < 8 or ow * oh > MAX_OUT_PIXELS:
        raise Fail("Ukuran hasil di luar batas", "Atur tinggi hasil atau rasio.")
    return photo, sample, method, normalize, interp, corners, ow, oh, rect_target(ow, oh)


# ----------------------------------------------------------------------------
# Endpoint
# ----------------------------------------------------------------------------
def api_rectify(p):
    photo, sample, method, normalize, interp, corners, ow, oh, target = prepare(p)
    t0 = time.perf_counter()
    H, info = solve_or_fail(target, corners, method, normalize)
    t_solve = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    out = to_u8(inverse_warp(photo, H, (ow, oh), interp))
    t_warp = time.perf_counter() - t0
    k_raw, k_hart = cond_pair(target, corners)
    other = "gauss" if method.startswith("lu") else "lu"
    try:
        H2, _ = solve_homography(target, corners, method=other, normalize=normalize)
        delta = float(np.max(np.abs(H - H2)))
    except ls.SingularMatrixError:
        delta = None
    doc = doc_of(sample)
    ps = None
    if doc is not None and doc.shape[1] == ow and doc.shape[0] == oh:
        ps = psnr(out, doc)
    return {"ok": True, "w": ow, "h": oh, "quick": bool(p.get("quick")), "method": method, "normalize": normalize,
            "image": data_url(out, "jpg" if p.get("quick") else "png"),
            "H": H, "residual": info["residual"], "cond_raw": k_raw, "cond_hart": k_hart,
            "t_solve_ms": t_solve, "t_warp_s": t_warp,
            "delta": delta, "delta_with": "Gauss" if other == "gauss" else "LU", "psnr": ps}


def api_spl(p):
    """Rincian SPL: sistem A|b, jejak eliminasi Gauss, faktor LU, substitusi, kondisi."""
    _, _, method, normalize, _, corners, ow, oh, target = prepare(dict(p, quick=False))
    H, info = solve_or_fail(target, corners, method, normalize)
    A, b = info["A"], info["b"]
    piv = not method.endswith("naive")
    trace: list = []
    U_g, c_g, nswap = ls.gauss_eliminate(A, b, pivoting=piv, trace=trace)
    L, U, perm = ls.lu_decompose(A, pivoting=piv)
    y = ls.forward_substitution(L, np.asarray(b, float)[perm], unit_diagonal=True)
    h = ls.back_substitution(U, y)
    h_gauss = ls.back_substitution(U_g, c_g)
    k_raw, k_hart = cond_pair(target, corners)
    steps = [{"k": t["k"], "pivot_row": t["pivot_row"], "swapped": t["swapped"], "pivot": t["pivot"],
              "multipliers": [[i, m] for i, m in t["multipliers"].items()], "A": t["A"], "b": t["b"]}
             for t in trace]
    return {"ok": True, "method": method, "normalize": normalize, "pivoting": piv, "A": A, "b": b, "trace": steps,
            "nswap": nswap, "L": L, "U": U, "perm": perm, "pa_lu_err": float(np.max(np.abs(A[perm] - L @ U))),
            "y": y, "h": h, "residual": ls.residual_norm(A, h, b),
            "dh": float(np.max(np.abs(h - h_gauss))), "cond_raw": k_raw, "cond_hart": k_hart}


def api_auto(p):
    photo, _ = photo_of(p.get("id"))
    try:
        c = find_document_corners(photo)
    except RuntimeError as e:
        raise Fail("Deteksi otomatis gagal", str(e))
    return {"ok": True, "corners": c}


def api_upload(body, name):
    rgb = read_image(body)
    if rgb is None:
        raise Fail("Berkas itu tidak dapat dibaca sebagai gambar.")
    h, w = rgb.shape[:2]
    scale = min(1.0, MAX_UPLOAD_SIDE / max(w, h))
    if scale < 1:
        rgb = cv2.resize(rgb, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)
        h, w = rgb.shape[:2]
    ok, buf = cv2.imencode(".jpg", np.ascontiguousarray(rgb[..., ::-1]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    with _lock:
        uid = f"u{int(time.time() * 1000)}"
        _uploads[uid] = {"rgb": rgb, "jpg": buf.tobytes()}
        while len(_uploads) > 6:
            _uploads.pop(next(iter(_uploads)))
    return {"ok": True, "id": uid, "w": w, "h": h, "scaled": scale < 1}


def api_contoh(_):
    A = np.array([[2, 1, 1], [4, 3, 3], [8, 7, 9]], float)
    b = np.array([4, 10, 24], float)
    trace: list = []
    U, c, _ = ls.gauss_eliminate(A, b, trace=trace)
    L, U2, perm = ls.lu_decompose(A)
    x = ls.lu_solve(L, U2, perm, b)
    return {"ok": True, "A": A, "b": b, "U": U, "L": L, "perm": perm, "x": x,
            "steps": [{"k": t["k"], "pivot_row": t["pivot_row"], "swapped": t["swapped"],
                       "multipliers": [[i, m] for i, m in t["multipliers"].items()]} for t in trace]}


def api_selftest(_):
    rng = np.random.default_rng(7)
    rand = lambda n: rng.uniform(-1, 1, (n, n))  # noqa: E731
    T = []

    def add(name, fn):
        try:
            ok, detail = fn()
        except Exception as e:  # noqa: BLE001 - uji harus melaporkan, bukan berhenti
            ok, detail = False, repr(e)
        T.append({"name": name, "ok": bool(ok), "detail": detail})

    def t1():
        A = np.array([[2, 1, 1], [4, 3, 3], [8, 7, 9]], float)
        b = np.array([4, 10, 24], float)
        L, U, perm = ls.lu_decompose(A)
        e = max(np.abs(ls.gauss_solve(A, b) - 1).max(), np.abs(ls.lu_solve(L, U, perm, b) - 1).max())
        return e < 1e-12, f"galat maks {e:.1e}"

    def t2():
        worst = 0.0
        for _ in range(8):
            A = rand(8)
            L, U, perm = ls.lu_decompose(A)
            worst = max(worst, float(np.abs(A[perm] - L @ U).max()))
        return worst < 1e-12, f"galat maks {worst:.1e}"

    def t3():
        L, U, _ = ls.lu_decompose(rand(8))
        return (np.array_equal(L, np.tril(L)) and np.array_equal(U, np.triu(U))
                and np.all(np.diag(L) == 1)), ""

    def t4():
        worst = 0.0
        for _ in range(8):
            A, b = rand(8), rng.uniform(0, 1, 8)
            L, U, perm = ls.lu_decompose(A)
            xa, xb = ls.gauss_solve(A, b), ls.lu_solve(L, U, perm, b)
            worst = max(worst, float(np.abs(xa - xb).max()))
            if ls.residual_norm(A, xa, b) > 1e-9:
                worst = 1.0
        return worst < 1e-9, f"selisih maks {worst:.1e}"

    def t5():
        A, b = np.array([[0, 1], [1, 1.0]]), np.array([1, 2.0])
        try:
            ls.gauss_solve(A, b, pivoting=False)
            failed = False
        except ls.SingularMatrixError:
            failed = True
        x = ls.gauss_solve(A, b)
        return failed and np.allclose(x, [1, 1]), f"x = {x.tolist()}"

    def t6():
        A = np.array([[1, 2, 3], [2, 4, 6], [1, 0, 1.0]])
        n = 0
        for fn in (lambda: ls.gauss_solve(A, np.ones(3)), lambda: ls.lu_decompose(A)):
            try:
                fn()
            except ls.SingularMatrixError:
                n += 1
        return n == 2, ""

    def t7():
        A = rand(6)
        e = float(np.abs(A @ ls.invert_lu(A) - np.eye(6)).max())
        return abs(ls.cond1(np.eye(3)) - 1) < 1e-12 and e < 1e-9, f"‖A·A⁻¹ − I‖∞ = {e:.1e}"

    def t8():
        Tt = rect_target(500, 1000)
        P = np.array([[802, 450], [2127, 461], [2015, 1839], [1055, 1749]], float)
        worst = 0.0
        for normalize in (False, True):
            for m in ("lu", "gauss"):
                H, _ = solve_homography(Tt, P, method=m, normalize=normalize)
                worst = max(worst, float(np.abs(apply_homography(H, Tt) - P).max()))
        return worst < 1e-6, f"galat sudut maks {worst:.1e} px"

    def t9():
        img = rng.integers(0, 256, (9, 12, 3)).astype(np.uint8)
        d = 0.0
        for mode in INTERPS:
            o = inverse_warp(img, np.eye(3), (11, 8), mode)
            d = max(d, float(np.abs(o - img[:8, :11]).max()))
        return d < 1e-9, f"selisih piksel maks {d:.1e}"

    def t10():
        Tt = rect_target(500, 1000)
        P = np.array([[802, 450], [2127, 461], [2015, 1839], [1055, 1749]], float)
        a, b2 = cond_pair(Tt, P)
        return a / b2 > 1000, f"{a:.2e} → {b2:.1f}"

    add("Contoh 3×3: Gauss dan LU memberi (1, 1, 1)", t1)
    add("P·A = L·U pada 8 matriks acak 8×8", t2)
    add("L segitiga bawah berdiagonal 1, U segitiga atas", t3)
    add("Gauss dan LU memberi solusi yang sama (acak 8×8)", t4)
    add("Pivot nol: Gauss naif gagal, berpivoting benar", t5)
    add("Matriks singular terdeteksi (Gauss dan LU)", t6)
    add("κ₁(I) = 1 dan A·A⁻¹ = I", t7)
    add("Homografi memetakan keempat sudut tepat (tanpa dan dengan Hartley)", t8)
    add("Inverse warping dengan H = identitas menyalin piksel", t9)
    add("Normalisasi Hartley menurunkan κ₁(A) minimal 1000×", t10)
    return {"ok": True, "tests": T}


def api_pytest(_):
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q", "--no-header", "-p", "no:cacheprovider"],
                           cwd=ROOT, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        raise Fail("pytest melewati batas waktu")
    out = (r.stdout + r.stderr).strip()
    return {"ok": r.returncode == 0, "code": r.returncode, "output": out[-4000:]}


def api_synthetic(_):
    rows = []
    for s in (s for s in sorted(CATALOG.values(), key=lambda r: r["id"]) if s["kind"] == "sintetis"):
        photo, doc = photo_of(s["id"])[0], doc_of(s)
        dh, dw = doc.shape[:2]
        T = rect_target(dw, dh)
        P = np.array(s["corners"], float)
        r = {}
        for m in ("lu", "gauss"):
            t0 = time.perf_counter()
            H, info = solve_homography(T, P, method=m)
            ts = (time.perf_counter() - t0) * 1000
            t1 = time.perf_counter()
            out = to_u8(inverse_warp(photo, H, (dw, dh), "bilinear"))
            r[m] = {"H": H, "info": info, "ts": ts, "tw": time.perf_counter() - t1, "ps": psnr(out, doc)}
        rows.append({"label": s["label"], "psnr_lu": r["lu"]["ps"], "psnr_gauss": r["gauss"]["ps"],
                     "dH": float(np.abs(r["lu"]["H"] - r["gauss"]["H"]).max()),
                     "residual": r["lu"]["info"]["residual"], "cond": ls.cond1(build_system(T, P)[0]),
                     "t_solve_ms": r["lu"]["ts"], "t_warp_s": r["lu"]["tw"]})
    return {"ok": True, "rows": rows, "note": f"PSNR memakai foto beresolusi penuh ({photo.shape[1]}×{photo.shape[0]}) dan ground truth sudut."}


def api_pivot(p):
    s = CATALOG.get(p.get("id"))
    if s is None:
        raise Fail("Foto contoh tidak ditemukan")
    T = rect_target(round(600 * s["aspect"]), 600) if s["kind"] == "nyata" else rect_target(s["doc"]["w"], s["doc"]["h"])
    P = np.array(s["corners"], float)
    ref, _ = solve_homography(T, P, method="lu")
    rows = []
    for m in ("lu", "gauss", "gauss_naive", "lu_naive"):
        for n in (False, True):
            try:
                H, info = solve_homography(T, P, method=m, normalize=n)
                rows.append({"method": m, "normalize": n, "ok": True, "residual": info["residual"],
                             "dH": float(np.abs(H - ref).max())})
            except ls.SingularMatrixError as e:
                rows.append({"method": m, "normalize": n, "ok": False, "step": getattr(e, "step", None)})
    return {"ok": True, "rows": rows}


def api_real(_):
    rows, thumbs = [], []
    for s in (s for s in sorted(CATALOG.values(), key=lambda r: r["id"]) if s["kind"] == "nyata"):
        photo = photo_of(s["id"])[0]
        w, h = round(600 * s["aspect"]), 600
        T = rect_target(w, h)
        P = np.array(s["corners"], float)
        Hl, il = solve_homography(T, P, method="lu", normalize=True)
        Hg, _ = solve_homography(T, P, method="gauss", normalize=True)
        out = to_u8(inverse_warp(photo, Hl, (w, h), "bilinear"))
        small = cv2.resize(out, (round(w * 0.5), round(h * 0.5)), interpolation=cv2.INTER_AREA)  # hanya untuk tampilan
        rows.append({"label": s["label"], "residual": il["residual"], "dH": float(np.abs(Hl - Hg).max()),
                     "cond_hart": cond_pair(T, P)[1]})
        thumbs.append({"label": s["label"], "image": data_url(small, "jpg")})
    return {"ok": True, "rows": rows, "thumbs": thumbs}


POST_ROUTES = {"/api/rectify": api_rectify, "/api/spl": api_spl, "/api/auto": api_auto, "/api/contoh": api_contoh,
               "/api/selftest": api_selftest, "/api/pytest": api_pytest, "/api/synthetic": api_synthetic,
               "/api/pivot": api_pivot, "/api/real": api_real}


# ----------------------------------------------------------------------------
# HTTP
# ----------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    server_version = "RektifikasiDemo/1.0"

    def log_message(self, fmt, *args):  # senyap; kesalahan dicetak manual
        pass

    def _send(self, code, body, ctype):
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass  # klien membatalkan permintaan (mis. titik digeser lagi)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(clean(obj), ensure_ascii=False, allow_nan=False).encode("utf8"),
                   "application/json; charset=utf-8")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            with open(os.path.join(WEB, "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if path == "/api/samples":
            return self._json({"ok": True, "samples": sample_list()})
        if path.startswith("/photo/"):
            pid = path[len("/photo/"):]
            if pid in CATALOG:
                with open(CATALOG[pid]["path"], "rb") as f:
                    return self._send(200, f.read(), "image/jpeg")
            if pid in _uploads:
                return self._send(200, _uploads[pid]["jpg"], "image/jpeg")
        if path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        self._send(404, b"tidak ditemukan", "text/plain; charset=utf-8")

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_UPLOAD_BYTES:
                raise Fail("Berkas terlalu besar", f"maksimum {MAX_UPLOAD_BYTES // 2**20} MB")
            raw = self.rfile.read(n)
            if path == "/api/upload":
                return self._json(api_upload(raw, ""))
            fn = POST_ROUTES.get(path)
            if fn is None:
                return self._send(404, b"tidak ditemukan", "text/plain; charset=utf-8")
            body = json.loads(raw.decode("utf8") or "{}")
            return self._json(fn(body))
        except Fail as f:
            return self._json({"ok": False, "title": f.title, "message": f.message, "explain": f.explain})
        except Exception as e:  # noqa: BLE001 - jangan jatuhkan server; laporkan ke klien
            print(f"[server] {path}: {e!r}", file=sys.stderr)
            return self._json({"ok": False, "title": "Kesalahan di server Python", "message": repr(e)}, 500)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Server demo pelurusan perspektif dokumen (semua hitungan di Python)")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-browser", action="store_true", help="jangan buka browser otomatis")
    args = ap.parse_args(argv)

    CATALOG.update(build_catalog())
    srv = None
    for port in range(args.port, args.port + 20):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if srv is None:
        print("tidak ada port kosong; coba --port lain", file=sys.stderr)
        return 1
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Demo berjalan di {url}  ({len(CATALOG)} foto contoh). Tekan Ctrl+C untuk berhenti.")
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nberhenti.")
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
