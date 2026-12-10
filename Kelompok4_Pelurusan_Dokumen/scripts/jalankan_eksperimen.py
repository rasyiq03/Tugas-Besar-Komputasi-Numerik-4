"""Menjalankan seluruh eksperimen dan menyimpan angka (hasil/hasil.json) + gambar (hasil/gambar/).

    python scripts/jalankan_eksperimen.py            # semua eksperimen
    python scripts/jalankan_eksperimen.py E2 E4      # sebagian saja (hasil lama dipertahankan)

np.linalg.solve / cv2.getPerspectiveTransform HANYA dipakai sebagai pembanding validasi (E1).
"""

from __future__ import annotations

import json
import os
import sys
import time
from fractions import Fraction

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from rektifikasi import linsolve as ls                                   # noqa: E402
from rektifikasi.corners import find_document_corners                    # noqa: E402
from rektifikasi.exact import solve_exact                                # noqa: E402
from rektifikasi.homography import (apply_homography, build_system,      # noqa: E402
                                    solve_homography, validate_corners)
from rektifikasi.metrics import corner_error, mse, psnr, rel_error       # noqa: E402
from rektifikasi.synth import SCENES, build_scene                        # noqa: E402
from rektifikasi.warp import inverse_warp                                # noqa: E402

OUT = os.path.join(ROOT, "hasil")
FIG = os.path.join(OUT, "gambar")
JSON_PATH = os.path.join(OUT, "hasil.json")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 220, "font.size": 10, "axes.titlesize": 11,
    "axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False, "axes.spines.right": False,
    "font.family": "DejaVu Sans",
})
C = {"gauss": "#1f77b4", "lu": "#d62728", "naive": "#7f7f7f", "ref": "#2ca02c", "acc": "#ff7f0e"}

_SCENES: dict = {}


def scene(name, tilt=None):
    key = (name, tilt)
    if key not in _SCENES:
        _SCENES[key] = build_scene(name, tilt)
    return _SCENES[key]


def load_results():
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, encoding="utf8") as f:
            return json.load(f)
    return {}


def save_results(res):
    with open(JSON_PATH, "w", encoding="utf8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)


def rel_err_exact(x, x_exact_frac):
    """Galat relatif per-komponen maksimum  max_i |x_i - x*_i| / |x*_i|  (x* = solusi eksak).

    Dipilih ketimbang norma-2 karena komponen h berbeda orde besar (h13 ~ 10^2, h31 ~ 10^-4);
    norma-2 akan tertutup komponen terbesar dan menyembunyikan galat komponen kecil.
    """
    return max(abs(float(Fraction(float(xi)) - xe)) / abs(float(xe)) for xi, xe in zip(x, x_exact_frac))


def savefig(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, name), bbox_inches="tight")
    plt.close(fig)


def grid_points(w, h, n=11):
    u, v = np.meshgrid(np.linspace(0, w - 1, n), np.linspace(0, h - 1, n))
    return np.stack([u.ravel(), v.ravel()], axis=1)


# =============================================================================
# E1  Verifikasi solver (Gauss vs LU vs pembanding) pada 3 skenario
# =============================================================================
def e1():
    out = {"scenes": {}}
    for name in SCENES:
        s = scene(name)
        h, w = s["doc"].shape[:2]
        td, tp = s["corners_doc"], s["corners_photo"]
        A, b = build_system(td, tp)
        Hl, il = solve_homography(td, tp, "lu")
        Hg, ig = solve_homography(td, tp, "gauss")
        h_ref = np.linalg.solve(A, b)                                  # pembanding saja
        Hcv = cv2.getPerspectiveTransform(td.astype(np.float32), tp.astype(np.float32))  # pembanding
        _, hx = solve_exact(A, b)
        nb = float(np.linalg.norm(b))
        L, U, perm = il["L"], il["U"], il["perm"]
        out["scenes"][name] = {
            "doc_size": [w, h], "corners_photo": tp.tolist(), "cond1": ls.cond1(A),
            "res_lu": il["residual"], "res_gauss": ig["residual"],
            "res_ref": ls.residual_norm(A, h_ref, b), "norm_b": nb,
            "relres_lu": il["residual"] / nb, "relres_gauss": ig["residual"] / nb,
            "err_lu_exact": rel_err_exact(il["h"], hx), "err_gauss_exact": rel_err_exact(ig["h"], hx),
            "err_ref_exact": rel_err_exact(h_ref, hx),
            "maxdiff_lu_gauss": float(np.max(np.abs(il["h"] - ig["h"]))),
            "relH_lu_vs_gt": rel_error(Hl, s["H_gt"]), "relH_gauss_vs_gt": rel_error(Hg, s["H_gt"]),
            "relH_lu_vs_cv": rel_error(Hl, Hcv / Hcv[2, 2]),
            "LU_PA_err": float(np.max(np.abs(A[perm] - L @ U))),
            "perm": perm.tolist(),
            "H_lu": Hl.tolist(),
        }
        if name == "a4_tilt35":
            out["A"], out["b"], out["L"], out["U"] = A.tolist(), b.tolist(), L.tolist(), U.tolist()
            out["h_lu"], out["h_gauss"] = il["h"].tolist(), ig["h"].tolist()
            out["x_gauss_sub"] = None
            # ambil tampilan U hasil Gauss untuk perbandingan dengan U dari LU
            Ug, cg, nsw = ls.gauss_eliminate(A, b, pivoting=True)
            out["U_gauss_maxdiff"] = float(np.max(np.abs(Ug - U)))
            out["gauss_swaps"] = int(nsw)
            # heatmap log|.| dari A, L, U
            fig, ax = plt.subplots(1, 3, figsize=(11, 3.6))
            for a_, M, t in zip(ax, [A, L, U], ["Matriks A (8×8)", "Faktor L", "Faktor U"]):
                Z = np.log10(np.abs(M) + 1e-12)
                Z = np.where(np.abs(M) == 0, np.nan, Z)
                im = a_.imshow(Z, cmap="viridis")
                a_.set_title(t)
                a_.set_xticks(range(8))
                a_.set_xticklabels([f"{i+1}" for i in range(8)])
                a_.set_yticks(range(8))
                a_.set_yticklabels([f"{i+1}" for i in range(8)])
                a_.grid(False)
                fig.colorbar(im, ax=a_, fraction=0.046, label="log$_{10}$|elemen|")
            fig.suptitle("Struktur dekomposisi LU (P·A = L·U) untuk skenario a4_tilt35 (elemen nol = kosong)")
            savefig(fig, "fig_struktur_LU.png")
    return out


# =============================================================================
# E2  Pivoting vs naif
# =============================================================================
def _try(fn):
    try:
        return fn(), None
    except ls.SingularMatrixError as e:
        return None, e


def e2():
    methods = [("gauss_naive", "Gauss naif"), ("gauss", "Gauss + partial pivoting"),
               ("lu_naive", "LU tanpa pivoting"), ("lu", "LU + pivoting (PA=LU)")]
    # (a) penataan baris baku (selang-seling): apakah Gauss naif bisa jalan?
    structural = {}
    for name in SCENES:
        s = scene(name)
        td, tp = s["corners_doc"], s["corners_photo"]
        row = {}
        for tag, shift in (("asli", 0.0), ("geser1", 1.0)):     # geser1: tidak ada koordinat target = 0
            row[tag] = {}
            for m, _ in methods:
                r, e = _try(lambda: solve_homography(td + shift, tp, m, tol=0.0))
                row[tag][m] = {"ok": e is None, "step": None if e is None else e.step,
                               "msg": None if e is None else str(e)}
        structural[name] = row

    # (b) penataan baris 'block' (naif tidak runtuh seketika): sapuan pivot awal eps
    s = scene("a4_tilt35")
    h, w = s["doc"].shape[:2]
    tp = s["corners_photo"]
    base = s["corners_doc"]
    eps_list = [1.0] + [10.0 ** (-k) for k in range(1, 9)]
    sweep = {}
    for dname, dt in (("float64", np.float64), ("float32", np.float32)):
        rows = []
        for eps in eps_list:
            td = base + eps                       # geser persegi target: pivot pertama = eps
            A, b = build_system(td, tp, "block")
            _, hx = solve_exact(A.astype(dt).astype(float), b.astype(dt).astype(float))
            row = {"eps": eps, "cond1": ls.cond1(A)}
            for m, _ in methods:
                r, e = _try(lambda: solve_homography(td, tp, m, tol=0.0, order="block", dtype=dt))
                if e is None:
                    H, info = r
                    row[m] = {"ok": True, "err": rel_err_exact(info["h"], hx),
                              "relres": info["residual"] / np.linalg.norm(b)}
                else:
                    row[m] = {"ok": False, "err": None, "relres": None, "step": e.step}
            rows.append(row)
        sweep[dname] = rows

    # (c) rotasi siklik korespondensi sudut (penataan block, eps = 0)
    orders = []
    for r in range(4):
        td = np.roll(base, -r, axis=0)
        tpp = np.roll(tp, -r, axis=0)
        A, b = build_system(td, tpp, "block")
        _, hx = solve_exact(A, b)
        row = {"first_target_corner": td[0].tolist(), "label": ["(0,0)", "(W-1,0)", "(W-1,H-1)", "(0,H-1)"][r]}
        for m, _ in methods:
            rr, e = _try(lambda: solve_homography(td, tpp, m, tol=0.0, order="block"))
            row[m] = {"ok": e is None, "step": None if e is None else e.step,
                      "err": None if e is not None else rel_err_exact(rr[1]["h"], hx)}
        orders.append(row)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.1), sharey=False)
    sty = {"gauss_naive": ("o-", C["naive"]), "gauss": ("s-", C["gauss"]),
           "lu_naive": ("^--", C["acc"]), "lu": ("d--", C["lu"])}
    for a_, dname in zip(ax, ("float64", "float32")):
        rows = sweep[dname]
        ex = np.array([r["eps"] for r in rows])
        for m, lab in methods:
            yv = np.array([r[m]["err"] if r[m]["ok"] else np.nan for r in rows], dtype=float)
            yv = np.maximum(yv, 1e-18)
            a_.loglog(ex, yv, sty[m][0], color=sty[m][1], label=lab, ms=4.5, lw=1.4, alpha=0.9)
        a_.set_xlabel("pivot awal ε = pergeseran sudut target (piksel)")
        a_.set_ylabel("galat relatif komponen h terhadap solusi eksak")
        a_.set_title(f"Presisi {dname}")
        a_.invert_xaxis()
        a_.legend(fontsize=8, loc="upper left")
    savefig(fig, "fig_pivoting_eps.png")
    return {"structural": structural, "sweep": sweep, "orders": orders}


# =============================================================================
# E3  Kondisi matriks vs skala koordinat; normalisasi Hartley; float64 vs float32
# =============================================================================
def e3():
    from rektifikasi.homography import _similarity_normalizer  # noqa: PLC0415
    s = scene("a4_tilt35")
    base, tp = s["corners_doc"], s["corners_photo"]
    h, w = s["doc"].shape[:2]
    scales = [0.05, 0.1, 0.25, 0.5, 1, 2, 4, 8, 16]
    rows = []
    for sc in scales:
        td, tpp = base * sc, tp * sc
        grid = grid_points(w, h) * sc
        gt_pts = apply_homography(s["H_gt"], grid / sc) * sc
        row = {"scale": sc}
        for norm in (False, True):
            if norm:
                Tt, _ = _similarity_normalizer(td)
                Tp, _ = _similarity_normalizer(tpp)
                A, b = build_system((Tt @ np.vstack([td.T, np.ones(4)]))[:2].T,
                                    (Tp @ np.vstack([tpp.T, np.ones(4)]))[:2].T)
            else:
                A, b = build_system(td, tpp)
            cell = {"cond1": ls.cond1(A)}
            for dname, dt in (("float64", np.float64), ("float32", np.float32)):
                H, info = solve_homography(td, tpp, "lu", normalize=norm, dtype=dt)
                _, hx = solve_exact(A.astype(dt).astype(float), b.astype(dt).astype(float))
                cell[dname] = {
                    "err_h": rel_err_exact(info["h"], hx),
                    "grid_err_px": float(np.mean(np.linalg.norm(apply_homography(H, grid) - gt_pts, axis=1)) / sc)}
            row["norm" if norm else "raw"] = cell
        rows.append(row)
    fig, ax = plt.subplots(1, 3, figsize=(14, 3.9))
    sc_ = np.array([r["scale"] for r in rows])
    ax[0].loglog(sc_, [r["raw"]["cond1"] for r in rows], "o-", color=C["lu"], label="koordinat piksel apa adanya")
    ax[0].loglog(sc_, [r["norm"]["cond1"] for r in rows], "s-", color=C["gauss"], label="dengan normalisasi (Hartley)")
    ax[0].set_xlabel("faktor skala resolusi")
    ax[0].set_ylabel("bilangan kondisi κ$_1$(A)")
    ax[0].set_title("Kondisi matriks A")
    ax[0].legend(fontsize=8)
    for a_, key, ttl, yl in ((ax[1], "err_h", "Galat solusi SPL", "galat relatif komponen h (vs eksak)"),
                             (ax[2], "grid_err_px", "Galat geometri akhir", "galat pemetaan titik interior (piksel)")):
        for dname, ls_ in (("float64", "-"), ("float32", "--")):
            a_.loglog(sc_, np.maximum([r["raw"][dname][key] for r in rows], 1e-18), "o" + ls_, color=C["lu"],
                      label=f"tanpa normalisasi, {dname}", ms=4)
            a_.loglog(sc_, np.maximum([r["norm"][dname][key] for r in rows], 1e-18), "s" + ls_, color=C["gauss"],
                      label=f"dengan normalisasi, {dname}", ms=4)
        a_.set_xlabel("faktor skala resolusi")
        a_.set_ylabel(yl)
        a_.set_title(ttl)
    ax[1].legend(fontsize=7)
    savefig(fig, "fig_kondisi_skala.png")
    return {"rows": rows}


# =============================================================================
# E4  Sensitivitas terhadap galat penentuan sudut (derau klik) -- Monte Carlo
# =============================================================================
def e4(n_trials=60, seed=0):
    s = scene("a4_tilt35")
    h, w = s["doc"].shape[:2]
    td, tp = s["corners_doc"], s["corners_photo"]
    step = 4
    wc, hc = (w + step - 1) // step, (h + step - 1) // step
    ref = s["doc"][::step, ::step][:hc, :wc]
    S = np.diag([step, step, 1.0])
    grid = grid_points(w, h, 11)
    gt_grid = apply_homography(s["H_gt"], grid)
    rng = np.random.default_rng(seed)
    sigmas = [0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0]
    rows = []
    for sg in sigmas:
        ps, ge, cd = [], [], []
        for _ in range(1 if sg == 0 else n_trials):
            tpn = tp + rng.normal(0, sg, tp.shape)
            H, info = solve_homography(td, tpn, "lu")
            out = inverse_warp(s["photo"], H @ S, (wc, hc))
            ps.append(psnr(out, ref))
            ge.append(float(np.mean(np.linalg.norm(apply_homography(H, grid) - gt_grid, axis=1))))
            cd.append(ls.cond1(info["A"]))
        rows.append({"sigma": sg, "psnr_mean": float(np.mean(ps)), "psnr_std": float(np.std(ps)),
                     "grid_err_mean": float(np.mean(ge)), "grid_err_std": float(np.std(ge)),
                     "cond_mean": float(np.mean(cd)), "n": len(ps)})
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9))
    sg = np.array([r["sigma"] for r in rows])
    ax[0].errorbar(sg, [r["psnr_mean"] for r in rows], [r["psnr_std"] for r in rows], fmt="o-", color=C["lu"],
                   capsize=3)
    ax[0].set_xlabel("simpangan baku galat sudut σ (piksel pada foto 3000×2250)")
    ax[0].set_ylabel("PSNR terhadap dokumen asli (dB)")
    ax[0].set_title("Kualitas hasil vs galat sudut")
    ax[1].errorbar(sg, [r["grid_err_mean"] for r in rows], [r["grid_err_std"] for r in rows], fmt="s-",
                   color=C["gauss"], capsize=3, label="galat pemetaan rata-rata")
    ax[1].plot(sg, sg, "--", color=C["naive"], label="y = σ (galat sudut)")
    ax[1].set_xlabel("simpangan baku galat sudut σ (piksel)")
    ax[1].set_ylabel("galat pemetaan titik interior (piksel)")
    ax[1].set_title("Perambatan galat sudut → seluruh dokumen")
    ax[1].legend(fontsize=8)
    savefig(fig, "fig_noise_sudut.png")
    return {"rows": rows, "n_trials": n_trials, "step": step}


# =============================================================================
# E5  Interpolasi: nearest vs bilinear + deteksi otomatis vs sudut sebenarnya (E8)
# =============================================================================
def e5_e8():
    res5, res8 = {}, {}
    fig, axs = plt.subplots(3, 3, figsize=(10.5, 13.5), gridspec_kw={"height_ratios": [1, 1, 1]})
    for r, name in enumerate(SCENES):
        s = scene(name)
        h, w = s["doc"].shape[:2]
        td, tp = s["corners_doc"], s["corners_photo"]
        t0 = time.perf_counter()
        auto = find_document_corners(s["photo"])
        t_det = time.perf_counter() - t0
        d = {"corner_err_px": corner_error(auto, tp), "detect_time_s": t_det, "auto": auto.tolist()}
        d["per_corner_err"] = np.linalg.norm(auto - tp, axis=1).tolist()
        pp = {}
        for lab, pts in (("gt", tp), ("auto", auto)):
            H, info = solve_homography(td, pts, "lu")
            for ip in ("nearest", "bilinear"):
                t0 = time.perf_counter()
                out = inverse_warp(s["photo"], H, (w, h), ip)
                dt = time.perf_counter() - t0
                pp[f"{lab}_{ip}"] = {"psnr": psnr(out, s["doc"]), "mse": mse(out, s["doc"]), "time_s": dt}
                if lab == "gt" and ip == "bilinear":
                    rect = np.clip(np.rint(out), 0, 255).astype(np.uint8)
                if lab == "gt":
                    if ip == "nearest":
                        rect_nn = np.clip(np.rint(out), 0, 255).astype(np.uint8)
        res5[name] = pp
        res8[name] = d
        # figur baris r
        ax = axs[r]
        ax[0].imshow(s["photo"])
        q = np.vstack([tp, tp[:1]])
        ax[0].plot(q[:, 0], q[:, 1], "-", color="#00d084", lw=1.4, label="sudut sebenarnya")
        ax[0].plot(auto[:, 0], auto[:, 1], "x", color="#ff3b30", ms=9, mew=2, label="deteksi otomatis")
        ax[0].set_title(f"(a) Foto miring — {name}")
        ax[0].legend(loc="lower right", fontsize=7)
        ax[1].imshow(rect)
        ax[1].set_title("(b) Hasil pelurusan (LU, bilinear)")
        ax[2].imshow(s["doc"])
        ax[2].set_title("(c) Dokumen asli (kebenaran dasar)")
        for a_ in ax:
            a_.set_xticks([])
            a_.set_yticks([])
            a_.grid(False)
            a_.set_anchor("N")
        # simpan crop untuk figur interpolasi (skenario a4)
        if name == "a4_tilt35":
            crop = (slice(380, 470), slice(30, 330))
            H, _ = solve_homography(td, tp, "lu")
            fig2, ax2 = plt.subplots(1, 3, figsize=(11, 2.9))
            for a_, img, t in zip(ax2, [s["doc"], rect_nn, rect],
                                  ["Dokumen asli", "Nearest neighbor", "Bilinear"]):
                a_.imshow(img[crop])
                a_.set_title(t)
                a_.set_xticks([])
                a_.set_yticks([])
                a_.grid(False)
            fig2.suptitle("Perbesaran teks (kotak 300×90 piksel) setelah pelurusan")
            savefig(fig2, "fig_interpolasi_crop.png")
    savefig(fig, "fig_hasil_utama.png")

    # E5b: interpolasi vs resolusi foto (foto diperkecil f x dengan rerata blok; hasil tetap ukuran dokumen)
    res5["resolusi"] = {}
    s = scene("a4_tilt35")
    h, w = s["doc"].shape[:2]
    td = s["corners_doc"]
    rows = []
    for f in (1, 2, 4, 8):
        ph = s["photo"].astype(np.float64)
        H0, W0 = ph.shape[:2]
        small = ph[: H0 - H0 % f, : W0 - W0 % f].reshape(H0 // f, f, W0 // f, f, 3).mean(axis=(1, 3))
        tp = (s["corners_photo"] + 0.5) / f - 0.5            # konvensi pusat piksel untuk rerata blok
        H, _ = solve_homography(td, tp, "lu")
        row = {"f": f, "photo_size": [small.shape[1], small.shape[0]]}
        for ip in ("nearest", "bilinear"):
            out = inverse_warp(small, H, (w, h), ip)
            row[ip] = psnr(out, s["doc"])
        rows.append(row)
    res5["resolusi"] = rows
    return res5, res8


# =============================================================================
# E6  Kompleksitas: hitung operasi & waktu
# =============================================================================
def e6():
    rng = np.random.default_rng(1)
    ns = [4, 8, 16, 32, 64, 128]
    rows = []
    for n in ns:
        A = rng.normal(size=(n, n)) + 0.5 * np.eye(n)
        b = rng.normal(size=n)
        cg, cl, cs = ls.OpCounter(), ls.OpCounter(), ls.OpCounter()
        ls.gauss_solve(A, b, counter=cg)
        L, U, p = ls.lu_decompose(A, counter=cl)
        ls.lu_solve(L, U, p, b, counter=cs)
        ci1, ci2 = ls.OpCounter(), ls.OpCounter()
        if n <= 64:
            ls.invert_gauss(A, counter=ci1)
            ls.invert_lu(A, counter=ci2)
        reps = max(3, int(4000 / n ** 1.5))
        def tm(fn):
            ts = []
            for _ in range(reps):
                t0 = time.perf_counter()
                fn()
                ts.append(time.perf_counter() - t0)
            return float(np.median(ts))
        rows.append({
            "n": n, "gauss_muldiv": cg.muldiv, "gauss_flops": cg.flops, "lu_factor_muldiv": cl.muldiv,
            "lu_factor_flops": cl.flops, "lu_solve_muldiv": cs.muldiv, "theory_n3_3": n ** 3 / 3,
            "inv_gauss_flops": ci1.flops if n <= 64 else None, "inv_lu_flops": ci2.flops if n <= 64 else None,
            "t_gauss": tm(lambda: ls.gauss_solve(A, b)), "t_lu_factor": tm(lambda: ls.lu_decompose(A)),
            "t_lu_solve": tm(lambda: ls.lu_solve(L, U, p, b)),
        })
    # kasus n = 8 (SPL homografi): hitung invers 8 kolom
    s = scene("a4_tilt35")
    A, b = build_system(s["corners_doc"], s["corners_photo"])
    ci1, ci2 = ls.OpCounter(), ls.OpCounter()
    ls.invert_gauss(A, counter=ci1)
    ls.invert_lu(A, counter=ci2)
    hom = {"inv_gauss_flops": ci1.flops, "inv_lu_flops": ci2.flops, "inv_gauss_muldiv": ci1.muldiv,
           "inv_lu_muldiv": ci2.muldiv}
    cg = ls.OpCounter()
    ls.gauss_solve(A, b, counter=cg)
    hom["gauss_solve_muldiv"] = cg.muldiv
    hom["gauss_solve_flops"] = cg.flops
    cl, cs = ls.OpCounter(), ls.OpCounter()
    L, U, p = ls.lu_decompose(A, counter=cl)
    ls.lu_solve(L, U, p, b, counter=cs)
    hom["lu_factor_muldiv"], hom["lu_solve_muldiv"] = cl.muldiv, cs.muldiv
    hom["lu_total_flops"] = cl.flops + cs.flops

    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9))
    n_ = np.array([r["n"] for r in rows], dtype=float)
    ax[0].loglog(n_, [r["gauss_muldiv"] for r in rows], "o-", color=C["gauss"], label="Gauss (eliminasi + subst. balik)")
    ax[0].loglog(n_, [r["lu_factor_muldiv"] for r in rows], "s--", color=C["lu"], label="LU: faktorisasi")
    ax[0].loglog(n_, [r["lu_solve_muldiv"] for r in rows], "^-", color=C["acc"], label="LU: 1× substitusi (L,U)")
    ax[0].loglog(n_, n_ ** 3 / 3, ":", color="k", label="$n^3/3$ (teori)")
    ax[0].loglog(n_, n_ ** 2, ":", color="gray", label="$n^2$ (teori)")
    ax[0].set_xlabel("ukuran sistem n")
    ax[0].set_ylabel("jumlah perkalian/pembagian")
    ax[0].set_title("Hitung operasi terukur vs teori")
    ax[0].legend(fontsize=7)
    ax[1].loglog(n_[:5], [r["inv_gauss_flops"] for r in rows[:5]], "o-", color=C["gauss"], label="invers: n× Gauss")
    ax[1].loglog(n_[:5], [r["inv_lu_flops"] for r in rows[:5]], "s-", color=C["lu"], label="invers: 1× LU + n× substitusi")
    ax[1].set_xlabel("ukuran sistem n")
    ax[1].set_ylabel("total operasi floating point")
    ax[1].set_title("Banyak ruas kanan (invers): LU menghemat")
    ax[1].legend(fontsize=8)
    savefig(fig, "fig_kompleksitas.png")
    return {"rows": rows, "n8": hom}


# =============================================================================
# E7  Sudut kemiringan kamera
# =============================================================================
def e7():
    angles = [0, 15, 30, 45, 60, 70, 78]
    rows = []
    for ang in angles:
        s = scene("a4_tilt35", tilt=float(ang))
        h, w = s["doc"].shape[:2]
        td, tp = s["corners_doc"], s["corners_photo"]
        A, b = build_system(td, tp)
        H, info = solve_homography(td, tp, "lu")
        out = inverse_warp(s["photo"], H, (w, h))
        row = {"tilt": ang, "cond1": ls.cond1(A), "psnr_gt": psnr(out, s["doc"]),
               "relres": info["residual"] / np.linalg.norm(b),
               "photo_quad_area_ratio": float(0.5 * abs(np.dot(tp[:, 0], np.roll(tp[:, 1], -1)) -
                                                        np.dot(tp[:, 1], np.roll(tp[:, 0], -1))) / (w * h)),
               "far_near_edge_ratio": float(np.linalg.norm(tp[1] - tp[0]) / np.linalg.norm(tp[2] - tp[3]))}
        try:
            auto = find_document_corners(s["photo"])
            H2, _ = solve_homography(td, auto, "lu")
            out2 = inverse_warp(s["photo"], H2, (w, h))
            row["corner_err_auto"] = corner_error(auto, tp)
            row["psnr_auto"] = psnr(out2, s["doc"])
        except Exception as e:      # noqa: BLE001
            row["corner_err_auto"], row["psnr_auto"] = None, None
            row["auto_fail"] = str(e)
        rows.append(row)
        _SCENES.pop(("a4_tilt35", float(ang)), None)       # hemat memori
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9))
    t_ = [r["tilt"] for r in rows]
    ax[0].plot(t_, [r["psnr_gt"] for r in rows], "o-", color=C["lu"], label="sudut sebenarnya")
    pa = [(r["tilt"], r["psnr_auto"]) for r in rows if r["psnr_auto"] is not None]
    ax[0].plot(*zip(*pa), "s--", color=C["gauss"], label="sudut otomatis")
    ax[0].set_xlabel("sudut kemiringan kamera (derajat)")
    ax[0].set_ylabel("PSNR terhadap dokumen asli (dB)")
    ax[0].set_title("Kualitas hasil vs kemiringan")
    ax[0].legend(fontsize=8)
    ax[1].semilogy(t_, [r["cond1"] for r in rows], "o-", color=C["acc"])
    ax[1].set_ylim(1e6, 1e7)
    ax[1].set_xlabel("sudut kemiringan kamera (derajat)")
    ax[1].set_ylabel("bilangan kondisi κ$_1$(A)")
    ax[1].set_title("Kondisi matriks A vs kemiringan")
    savefig(fig, "fig_tilt.png")
    return {"rows": rows}


# =============================================================================
# E9  Kasus degenerat
# =============================================================================
def e9():
    s = scene("a4_tilt35")
    td = s["corners_doc"]
    tp = s["corners_photo"].copy()
    out = {}
    col = np.array([[100, 100], [400, 400], [700, 700], [1000, 1000]], dtype=float)
    try:
        solve_homography(td, col, "lu")
        out["empat_titik_segaris"] = "tidak terdeteksi (tidak diharapkan)"
    except ls.SingularMatrixError as e:
        out["empat_titik_segaris"] = str(e)
    tp3 = tp.copy()
    tp3[2] = tp3[0] + 0.5 * (tp3[1] - tp3[0])               # sudut ke-3 diletakkan di garis sudut 1-2
    try:
        solve_homography(td, tp3, "lu")
        out["tiga_titik_segaris"] = "tidak terdeteksi"
    except ls.SingularMatrixError as e:
        out["tiga_titik_segaris"] = str(e)
    try:
        H3, _ = solve_homography(td, tp3, "lu")
        out["tiga_titik_segaris_detH_rel"] = float(abs(np.linalg.det(H3)) / np.linalg.norm(H3) ** 3)
    except ls.SingularMatrixError:
        pass
    try:
        validate_corners(tp3)
        out["validate_tiga_segaris"] = "lolos (tidak diharapkan)"
    except ValueError as e:
        out["validate_tiga_segaris"] = str(e)
    H0, _ = solve_homography(td, tp, "lu")
    out["normal_detH_rel"] = float(abs(np.linalg.det(H0)) / np.linalg.norm(H0) ** 3)
    near = tp.copy()
    near[2] = tp[0] + 0.5 * (tp[1] - tp[0]) + np.array([0.0, 1e-3])      # hampir segaris
    A, b = build_system(td, near)
    try:
        H, info = solve_homography(td, near, "lu")
        out["hampir_segaris_cond1"] = ls.cond1(A)
    except ls.SingularMatrixError as e:
        out["hampir_segaris_cond1"] = str(e)
    return out


EXPERIMENTS = {"E1": e1, "E2": e2, "E3": e3, "E4": e4, "E5": e5_e8, "E6": e6, "E7": e7, "E9": e9}


def main():
    wanted = [a.upper() for a in sys.argv[1:]] or list(EXPERIMENTS)
    res = load_results()
    for key in wanted:
        t0 = time.perf_counter()
        print(f"[{key}] ...", flush=True)
        r = EXPERIMENTS[key]()
        if key == "E5":
            res["E5_interpolasi"], res["E8_sudut_otomatis"] = r
        else:
            res[key] = r
        save_results(res)
        print(f"[{key}] selesai {time.perf_counter() - t0:.1f}s", flush=True)
    print("tersimpan:", JSON_PATH)


if __name__ == "__main__":
    main()
