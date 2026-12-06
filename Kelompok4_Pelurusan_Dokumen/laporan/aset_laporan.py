"""Membuat gambar persamaan (mathtext) dan diagram alir untuk laporan -> laporan/aset/."""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

from docx_helpers import render_blocks, render_math

HERE = os.path.dirname(os.path.abspath(__file__))
ASET = os.path.join(HERE, "aset")
os.makedirs(ASET, exist_ok=True)


def P(name):
    return os.path.join(ASET, name + ".png")


def build_equations():
    m = render_math
    # --- homografi
    render_blocks([("M", [["x'"], ["y'"], ["w'"]]), "=",
                   ("M", [["h_{11}", "h_{12}", "h_{13}"], ["h_{21}", "h_{22}", "h_{23}"], ["h_{31}", "h_{32}", "1"]]),
                   ("M", [["u"], ["v"], ["1"]])], P("eq_homografi"))
    m(r"x=\frac{x'}{w'}=\frac{h_{11}u+h_{12}v+h_{13}}{h_{31}u+h_{32}v+1},\qquad "
      r"y=\frac{y'}{w'}=\frac{h_{21}u+h_{22}v+h_{23}}{h_{31}u+h_{32}v+1}", P("eq_rasional"))
    m(r"h_{11}u+h_{12}v+h_{13}-h_{31}ux-h_{32}vx=x", P("eq_lin_x"))
    m(r"h_{21}u+h_{22}v+h_{23}-h_{31}uy-h_{32}vy=y", P("eq_lin_y"))
    rows = []
    for i in range(1, 5):
        rows.append([f"u_{i}", f"v_{i}", "1", "0", "0", "0", f"-u_{i}x_{i}", f"-v_{i}x_{i}"])
        rows.append(["0", "0", "0", f"u_{i}", f"v_{i}", "1", f"-u_{i}y_{i}", f"-v_{i}y_{i}"])
    hs = [["h_{11}"], ["h_{12}"], ["h_{13}"], ["h_{21}"], ["h_{22}"], ["h_{23}"], ["h_{31}"], ["h_{32}"]]
    bs = [[f"x_{i}"] if k == 0 else [f"y_{i}"] for i in range(1, 5) for k in range(2)]
    render_blocks([("M", rows), ("M", hs), "=", ("M", bs)], P("eq_Ahb"), fontsize=10)
    # --- Gauss
    m(r"m_{ik}=\frac{a_{ik}^{(k)}}{a_{kk}^{(k)}},\qquad R_i\leftarrow R_i-m_{ik}\,R_k,\qquad i=k+1,\dots,n", P("eq_elim"))
    m(r"p=\mathrm{arg\,max}_{\,i\geq k}\ \left|a_{ik}^{(k)}\right|,\qquad R_k\leftrightarrow R_p", P("eq_pivot"))
    m(r"x_n=\frac{c_n}{u_{nn}},\qquad x_i=\frac{c_i-\sum_{j=i+1}^{n}u_{ij}\,x_j}{u_{ii}},\quad i=n-1,\dots,1", P("eq_back"))
    # --- LU
    m(r"PA=LU,\qquad L\mathbf{y}=P\mathbf{b},\qquad U\mathbf{x}=\mathbf{y}", P("eq_lu"))
    m(r"y_i=(P\mathbf{b})_i-\sum_{j=1}^{i-1}l_{ij}\,y_j,\quad i=1,\dots,n", P("eq_fwd"))
    m(r"T_{\mathrm{faktorisasi}}\approx\frac{n^{3}}{3},\qquad T_{\mathrm{substitusi}}\approx n^{2}\qquad(\mathrm{kali/bagi})", P("eq_ops"))
    m(r"\kappa(A)=\|A\|\,\|A^{-1}\|,\qquad \frac{\|\delta\mathbf{x}\|}{\|\mathbf{x}\|}\ \lesssim\ \kappa(A)\left(\frac{\|\delta A\|}{\|A\|}+\frac{\|\delta\mathbf{b}\|}{\|\mathbf{b}\|}\right)", P("eq_cond"))
    m(r"\varepsilon_{\mathrm{mesin}}=2^{-52}\approx 2{,}2\times10^{-16}\ (\mathrm{float64}),\qquad 2^{-23}\approx 1{,}2\times10^{-7}\ (\mathrm{float32})", P("eq_eps"))
    # --- normalisasi
    render_blocks(["T=", ("M", [["s", "0", "-s\\,c_x"], ["0", "s", "-s\\,c_y"], ["0", "0", "1"]]),
                   r",\quad s=\frac{\sqrt{2}}{\bar d}"], P("eq_T"))
    m(r"H=T_{x}^{-1}\,\hat{H}\,T_{u}", P("eq_denorm"))
    # --- warping & interpolasi
    m(r"f(x,y)=(1-a)(1-b)\,f_{00}+a(1-b)\,f_{10}+(1-a)\,b\,f_{01}+a\,b\,f_{11}", P("eq_bilinear"))
    m(r"a=x-\lfloor x\rfloor,\qquad b=y-\lfloor y\rfloor", P("eq_ab"))
    # --- metrik
    m(r"\mathrm{MSE}=\frac{1}{N}\sum_{i=1}^{N}\left(I_i-\hat{I}_i\right)^{2},\qquad \mathrm{PSNR}=10\log_{10}\frac{255^{2}}{\mathrm{MSE}}", P("eq_mse"))
    m(r"r=\|A\mathbf{h}-\mathbf{b}\|_2,\qquad e_{\mathrm{komp}}=\max_i\frac{|h_i-h_i^{*}|}{|h_i^{*}|}", P("eq_res"))
    # --- model kamera
    m(r"H_{gt}=K\,[\,\mathbf{r}_1\ \ \mathbf{r}_2\ \ \mathbf{t}\,]\,M,\qquad R=R_y(\mathrm{yaw})\,R_x(\mathrm{tilt})\,R_z(\mathrm{roll})", P("eq_kamera"))


def box(ax, x, y, w, h, text, fc="#e8f0fe", ec="#1f4e9c", fs=9):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.3))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, wrap=True)


def arrow(ax, x0, y0, x1, y1, label=None):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.2))
    if label:
        ax.text((x0 + x1) / 2 + 0.08, (y0 + y1) / 2, label, fontsize=8, va="center", ha="left", color="#333")


def build_flowchart():
    fig, ax = plt.subplots(figsize=(6.4, 9.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14.6)
    ax.axis("off")
    ys = [13.9, 12.5, 11.1, 9.7, 8.3]
    labels = ["MULAI: foto dokumen miring\n(citra RGB, 3000×2250 px)",
              "Cari 4 sudut dokumen (x$_i$, y$_i$)\notomatis (jarak warna latar + Otsu/BFS)\natau manual (klik)",
              "Validasi sudut: tidak ada 3 titik segaris\nTentukan ukuran hasil W×H\nSudut target (u$_i$, v$_i$) = sudut persegi panjang",
              "Susun SPL 8×8:  A h = b\n(4 pasang titik → 8 persamaan linier)",
              ]
    box(ax, 5, ys[0], 6.2, 1.0, labels[0], fc="#d9f2e6", ec="#1b7f4d")
    box(ax, 5, ys[1], 7.4, 1.25, labels[1])
    box(ax, 5, ys[2], 7.8, 1.25, labels[2])
    box(ax, 5, ys[3], 6.6, 1.0, labels[3])
    for a, b in zip(ys[:3], ys[1:4]):
        arrow(ax, 5, a - 0.55, 5, b + 0.65)
    # keputusan metode
    arrow(ax, 5, ys[3] - 0.55, 5, 8.55)
    ax.add_patch(Polygon([[5, 8.6], [8.0, 7.6], [5, 6.6], [2.0, 7.6]], closed=True, fc="#fff4d6", ec="#b8860b", lw=1.3))
    ax.text(5, 7.6, "Pilih metode SPL", ha="center", va="center", fontsize=9)
    box(ax, 1.9, 5.4, 3.3, 1.0, "Eliminasi Gauss\n+ partial pivoting\n→ substitusi balik", fc="#fde8e8", ec="#b22222", fs=8.5)
    box(ax, 8.1, 5.4, 3.3, 1.0, "Dekomposisi LU (PA = LU)\n→ substitusi maju\n→ substitusi balik", fc="#fde8e8", ec="#b22222", fs=8.5)
    arrow(ax, 3.2, 7.2, 1.9, 5.95)
    arrow(ax, 6.8, 7.2, 8.1, 5.95)
    ax.text(2.1, 6.75, "Gauss", fontsize=8)
    ax.text(7.6, 6.75, "LU", fontsize=8)
    box(ax, 5, 3.7, 7.6, 1.0, "Pivot ≈ 0 (singular)?  → hentikan, minta sudut baru\nSelain itu: h → matriks H 3×3 (h$_{33}$ = 1)\nHitung residual ‖A h − b‖$_2$", fc="#fff4d6", ec="#b8860b", fs=8.5)
    arrow(ax, 1.9, 4.85, 4.0, 4.25)
    arrow(ax, 8.1, 4.85, 6.0, 4.25)
    box(ax, 5, 2.2, 7.6, 1.2, "Inverse warping: untuk tiap piksel hasil (u, v)\n(x, y) = H(u, v)  →  intensitas = interpolasi\nbilinear (atau nearest) pada foto di (x, y)")
    arrow(ax, 5, 3.15, 5, 2.85)
    box(ax, 5, 0.6, 7.6, 1.0, "Evaluasi: MSE, PSNR, galat sudut, residual\nSELESAI: citra dokumen tegak", fc="#d9f2e6", ec="#1b7f4d", fs=8.5)
    arrow(ax, 5, 1.55, 5, 1.15)
    fig.savefig(P("fig_alir"), dpi=220, bbox_inches="tight")
    plt.close(fig)


def main():
    build_equations()
    build_flowchart()


if __name__ == "__main__":
    main()
