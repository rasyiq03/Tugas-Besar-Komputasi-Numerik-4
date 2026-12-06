"""Isi laporan (teks, tabel, gambar). Semua angka hasil eksperimen dibaca dari hasil/hasil.json."""

from __future__ import annotations

import ast
import inspect
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from docx.enum.text import WD_ALIGN_PARAGRAPH                                  # noqa: E402
from docx.shared import Cm, Pt                                                 # noqa: E402

import docx_helpers as dh                                                      # noqa: E402
from rektifikasi import corners as m_corners                                   # noqa: E402
from rektifikasi import homography as m_hom                                    # noqa: E402
from rektifikasi import linsolve as m_ls                                       # noqa: E402
from rektifikasi import warp as m_warp                                         # noqa: E402

R = json.load(open(os.path.join(ROOT, "hasil", "hasil.json"), encoding="utf8"))
GAMBAR = os.path.join(ROOT, "hasil", "gambar")
ASET = os.path.join(HERE, "aset")


def A_(name):
    return os.path.join(ASET, name + ".png")


def G_(name):
    return os.path.join(GAMBAR, name + ".png")


# ------------------------------------------------------------------ format angka (koma desimal)
def num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def sci(x, d=1):
    if x == 0:
        return "0"
    e = int(np.floor(np.log10(abs(x))))
    m = x / 10 ** e
    if round(m, d) >= 10:
        m, e = m / 10, e + 1
    return f"{m:.{d}f}".replace(".", ",") + f"×10^{{{e}}}"


def src(func, with_doc=False):
    code = inspect.getsource(func)
    if with_doc:
        return code
    tree = ast.parse(code)
    fn = tree.body[0]
    doc = fn.body[0]
    if isinstance(doc, ast.Expr) and isinstance(getattr(doc, "value", None), ast.Constant) \
            and isinstance(doc.value.value, str):
        lines = code.split("\n")
        code = "\n".join(lines[: doc.lineno - 1] + lines[doc.end_lineno:])
    return code


HEADS: list[tuple[int, str]] = []


def H(doc, text, level=1):
    HEADS.append((level, text))
    return dh.heading(doc, text, level)


# ================================================================== HALAMAN AWAL
JUDUL = ("Implementasi Penyelesaian Sistem Persamaan Linier Menggunakan Eliminasi Gauss dan "
         "Dekomposisi LU untuk Rektifikasi Perspektif Citra Dokumen")
ANGGOTA = [("Diaz Putri", "241524006"), ("Muhammad Nabil Syauqi Rasyiq", "241524018"),
           ("Zaidan Arkan", "241524030"), ("Mario", "241524013")]


def cover(doc):
    def c(text, size=12, bold=False, before=0, after=0, italic=False, color=None):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        dh.set_run_font(r, size=size, bold=bold, italic=italic, color=color)
        return p

    c("TUGAS BESAR", 14, True, 0, 0)
    c("KOMPUTASI NUMERIK", 14, True, 0, 14)
    c("LAPORAN AKHIR", 12, False, 0, 30)
    c(JUDUL.upper(), 15, True, 0, 30)
    logo = os.path.join(HERE, "aset", "logo_polban.png")
    if os.path.exists(logo):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(logo, width=Cm(4.2))
    else:
        c("[ Tempatkan logo resmi Politeknik Negeri Bandung di sini ]", 10, False, 40, 40, True, (128, 128, 128))
    c("Kelompok 4", 12, True, 0, 6)
    c("Disusun oleh:", 12, False, 0, 4)
    for nama, nim in ANGGOTA:
        c(f"{nama}  ({nim})", 12, False, 0, 0)
    c("Program Studi Teknik Informatika", 12, True, 60, 0)
    c("Jurusan Teknik Komputer dan Informatika", 12, True, 0, 0)
    c("Politeknik Negeri Bandung", 12, True, 0, 0)
    c("2026", 12, True, 0, 0)


def kata_pengantar(doc):
    h = doc.add_paragraph()
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    dh.add_runs(h, "KATA PENGANTAR", size=14, bold=True)
    h.paragraph_format.space_after = Pt(12)
    for t in [
        "Puji syukur penulis panjatkan ke hadirat Tuhan Yang Maha Esa atas terselesaikannya Tugas Besar "
        "mata kuliah Komputasi Numerik dengan topik *Pelurusan Perspektif Dokumen Miring (Perspective "
        "Rectification)*. Laporan ini memaparkan perancangan, implementasi, dan pengujian aplikasi pelurus "
        "dokumen yang menyerupai alur kerja aplikasi pemindai dokumen di ponsel, dengan seluruh inti numeriknya "
        "(Eliminasi Gauss, Dekomposisi LU, dan interpolasi bilinear) ditulis sendiri tanpa memanggil penyelesai "
        "instan pada pustaka.",
        "Dalam pengerjaannya, penulis tidak hanya menerapkan rumus yang tersedia, tetapi juga mengujinya: "
        "membandingkan Eliminasi Gauss dengan dan tanpa *pivoting*, menimbang pengaruh kondisi matriks, "
        "mengukur perambatan galat penentuan sudut, serta membandingkan metode interpolasi. Seluruh angka dalam "
        "laporan dihasilkan oleh program yang disertakan dan dapat dijalankan ulang.",
        "Penulis mengucapkan terima kasih kepada dosen pengampu mata kuliah Komputasi Numerik atas bimbingan "
        "dan umpan balik selama perkuliahan, serta kepada seluruh anggota kelompok atas kerja sama yang baik. "
        "Penulis menyadari laporan ini masih memiliki keterbatasan; kritik dan saran yang membangun sangat "
        "diharapkan.",
    ]:
        dh.body(doc, t)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(18)
    dh.add_runs(p, "Bandung, Desember 2026")
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    dh.add_runs(p2, "Penulis")


def daftar(doc, title, instr, entries):
    h = doc.add_paragraph()
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.space_after = Pt(12)
    dh.add_runs(h, title, size=14, bold=True)
    dh.add_toc(doc, instr, entries)


# ================================================================== BAB 1
def bab1(doc, cnt):
    cnt.new_chapter(1)
    H(doc, "BAB 1\nPENDAHULUAN", 1)
    H(doc, "1.1 Latar Belakang", 2)
    dh.body(doc, "Memotret dokumen dengan kamera ponsel hampir selalu menghasilkan citra yang miring: kertas tampak "
                 "seperti trapesium, sisi yang lebih jauh dari lensa tampak lebih pendek, dan garis teks yang "
                 "sebenarnya sejajar terlihat saling mendekat. Gejala ini adalah distorsi perspektif. Aplikasi "
                 "pemindai dokumen seperti CamScanner mengatasinya dengan *merektifikasi* citra, yaitu "
                 "memetakan kembali empat sudut kertas ke sebuah persegi panjang sehingga dokumen tampak seperti "
                 "dipindai dari arah tegak lurus.")
    dh.body(doc, "Secara geometri, hubungan antara titik pada bidang dokumen dan titik pada foto adalah transformasi "
                 "proyektif (homografi) yang dinyatakan oleh matriks 3×3. Persamaan yang menghubungkan koordinat "
                 "keduanya berbentuk pecahan rasional sehingga tidak linier terhadap parameter matriks. Menyelesaikannya "
                 "secara analitik untuk setiap foto tidak praktis. Namun, dengan mengalikan silang penyebutnya, persamaan "
                 "tersebut dapat ditulis ulang sebagai persamaan **linier** terhadap delapan parameter yang tidak "
                 "diketahui. Empat pasang titik sudut menghasilkan delapan persamaan, yaitu Sistem Persamaan Linier (SPL) "
                 "berukuran 8×8. Di sinilah metode numerik berperan: Eliminasi Gauss dan Dekomposisi LU dipakai untuk "
                 "menyelesaikan SPL tersebut dengan cepat dan stabil.")
    dh.body(doc, "Tugas besar ini mengimplementasikan seluruh alur tersebut dari dasar. Penekanannya bukan hanya pada "
                 "\"hasilnya benar\", tetapi pada pemahaman numeriknya: mengapa *pivoting* diperlukan, kapan solusi "
                 "SPL dapat dipercaya, bagaimana galat penentuan sudut merambat ke seluruh citra, dan bagian mana dari "
                 "alur yang sebenarnya menentukan kualitas hasil.")
    H(doc, "1.2 Rumusan Masalah", 2)
    dh.bullets(doc, [
        "Bagaimana menyusun matriks koefisien A (8×8) dan vektor konstanta b (8×1) dari empat pasang titik sudut "
        "dokumen untuk menentukan parameter homografi?",
        "Bagaimana mengimplementasikan Eliminasi Gauss (dengan *partial pivoting*) dan Dekomposisi LU untuk "
        "menyelesaikan SPL parameter transformasi perspektif tersebut?",
        "Bagaimana perbandingan akurasi numerik dan stabilitas komputasi antara Eliminasi Gauss naif tanpa "
        "*pivoting* dan dengan *partial pivoting* ketika elemen pivot mendekati nol?",
    ], numbered=True)
    H(doc, "1.3 Tujuan", 2)
    dh.bullets(doc, [
        "Mengembangkan penyelesai SPL Eliminasi Gauss (dengan *partial pivoting*) dan Dekomposisi LU tanpa "
        "`numpy.linalg.solve` atau penyelesai instan lainnya.",
        "Menerapkan solusi parameter homografi untuk pemetaan balik (*inverse warping*) koordinat citra sehingga "
        "dokumen miring menjadi tegak.",
        "Membangun sistem pelurus dokumen otomatis (deteksi sudut, penyelesaian SPL, warping) beserta mode manual "
        "yang menyerupai alur aplikasi pemindai, dengan hasil yang diukur secara kuantitatif.",
        "Menganalisis galat dan stabilitas: perbandingan Gauss dengan/tanpa *pivoting*, residual dan galat terhadap "
        "solusi eksak, kondisi matriks, sensitivitas terhadap galat sudut, serta biaya komputasi.",
    ], numbered=True)
    H(doc, "1.4 Manfaat", 2)
    dh.body(doc, "**Manfaat akademis**: memperlihatkan secara empiris konsep yang diajarkan di kelas, yaitu *pivoting*, "
                 "galat pembulatan, bilangan kondisi, dan biaya operasi, pada satu kasus nyata yang divisualisasikan. "
                 "**Manfaat praktis**: menghasilkan perangkat pelurus dokumen yang dapat dijalankan dari baris perintah, "
                 "berikut pustaka kecil yang transparan (tanpa *black-box*) sehingga mudah dipelajari dan dikembangkan, "
                 "misalnya untuk digitalisasi nota, kartu, atau lembar kerja.")
    H(doc, "1.5 Batasan Masalah", 2)
    dh.bullets(doc, [
        "Dokumen dianggap **bidang datar berbentuk segi empat**; empat sudutnya terlihat utuh di foto. Dokumen yang "
        "melengkung atau sebagian terpotong tidak dibahas.",
        "Model kamera adalah lubang jarum (*pinhole*) tanpa distorsi lensa. Koreksi distorsi lensa adalah topik terpisah.",
        "Evaluasi kuantitatif memakai **data uji sintetis** (tiga dokumen yang diproyeksikan dengan model kamera "
        "bersudut diketahui) karena kebenaran dasar (*ground truth*) homografi dan dokumen aslinya diketahui. "
        "Program tetap dapat dijalankan pada foto nyata, tetapi hasilnya tidak diukur secara kuantitatif di laporan ini.",
        "Deteksi sudut otomatis bersifat sederhana (jarak warna latar, ambang, komponen terbesar) dan mengandalkan "
        "latar yang relatif seragam; untuk kasus lain disediakan masukan sudut manual.",
        "Perhitungan memakai aritmetika floating point 64-bit (float64); float32 hanya dipakai pada eksperimen "
        "tertentu untuk memperbesar pengaruh galat pembulatan.",
        "Rasio panjang-lebar asli dokumen tidak dapat dipulihkan dari empat titik tanpa asumsi tambahan, sehingga "
        "ukuran citra hasil diperkirakan dari sisi kuadrilateral atau diberikan pengguna (misalnya rasio A4).",
    ])


# ================================================================== BAB 2
def bab2(doc, cnt):
    cnt.new_chapter(2)
    H(doc, "BAB 2\nTINJAUAN PUSTAKA", 1)
    H(doc, "2.1 Konsep Dasar Komputasi Numerik Terkait Topik", 2)
    dh.body(doc, "Komputasi numerik menyelesaikan masalah matematika dengan operasi aritmetika berhingga. Dua jenis "
                 "galat selalu hadir. **Galat pemotongan** (*truncation error*) muncul ketika proses tak hingga "
                 "dipotong menjadi berhingga; pada Eliminasi Gauss yang bersifat langsung (*direct*) galat jenis ini "
                 "praktis tidak ada, tetapi muncul pada interpolasi, yang mengaproksimasi fungsi intensitas kontinu "
                 "dari sampel piksel. **Galat pembulatan** (*round-off error*) muncul karena bilangan real disimpan "
                 "dengan jumlah digit berhingga; pada float64 setiap operasi memiliki galat relatif hingga "
                 "kira-kira ε_{mesin}:")
    dh.equation(doc, cnt, A_("eq_eps"))
    dh.body(doc, "Pada algoritma yang tidak stabil, galat pembulatan kecil itu dapat diperbesar berulang kali hingga "
                 "merusak hasil. Karena itu dibedakan antara *kondisi masalah* (seberapa sensitif solusi terhadap "
                 "gangguan data, sifat masalah itu sendiri) dan *kestabilan algoritma* (seberapa baik algoritma "
                 "menahan galat pembulatan, sifat cara menyelesaikannya). Pembedaan ini penting pada bab hasil karena "
                 "kedua hal tersebut diamati terpisah.")
    H(doc, "2.2 Teori Metode Numerik yang Digunakan", 2)
    H(doc, "2.2.1 Homografi dan linearisasinya", 3)
    dh.body(doc, "Misalkan (u, v) adalah koordinat pada citra hasil (dokumen tegak) dan (x, y) koordinat pada foto miring. "
                 "Transformasi proyektif dinyatakan dengan koordinat homogen:")
    dh.equation(doc, cnt, A_("eq_homografi"))
    dh.body(doc, "dengan x = x′/w′ dan y = y′/w′. Elemen h_{33} dinormalkan menjadi 1 sehingga tersisa delapan "
                 "parameter bebas (matriks proyektif hanya ditentukan sampai faktor skala). Dalam bentuk koordinat Kartesius:")
    dh.equation(doc, cnt, A_("eq_rasional"))
    dh.body(doc, "Persamaan ini tidak linier terhadap h_{ij}. Mengalikan kedua sisi dengan penyebut h_{31}u + h_{32}v + 1 "
                 "dan memindahkan suku yang memuat h_{31} dan h_{32} ke ruas kiri memberikan dua persamaan linier "
                 "untuk setiap pasangan titik:")
    dh.equation(doc, cnt, A_("eq_lin_x"))
    dh.equation(doc, cnt, A_("eq_lin_y"))
    dh.body(doc, "Empat pasang titik (u_{i}, v_{i}) → (x_{i}, y_{i}), i = 1…4, menghasilkan SPL 8×8 A**h** = **b**:")
    dh.equation(doc, cnt, A_("eq_Ahb"), scale=0.55)
    dh.body(doc, "Matriks A memiliki struktur blok yang jarang (banyak elemen nol) karena setiap persamaan hanya melibatkan "
                 "tiga dari delapan parameter pertama (baris-x memakai h_{11}, h_{12}, h_{13} dan baris-y memakai "
                 "h_{21}, h_{22}, h_{23}) serta dua parameter bersama h_{31}, h_{32}. Struktur ini berimplikasi langsung pada "
                 "perilaku *pivoting* (lihat Bab 4). Solusi tunggal ada bila tidak ada tiga dari empat titik (pada citra hasil "
                 "maupun foto) yang segaris.")
    H(doc, "2.2.2 Eliminasi Gauss dengan partial pivoting", 3)
    dh.body(doc, "Eliminasi Gauss mengubah [A | **b**] menjadi bentuk segitiga atas [U | **c**] melalui operasi baris. "
                 "Pada langkah ke-k, pengali m_{ik} menghapus elemen di bawah diagonal kolom k:")
    dh.equation(doc, cnt, A_("eq_elim"))
    dh.body(doc, "Pada Gauss **naif**, pivot a_{kk} dipakai apa adanya. Jika pivot bernilai nol, pembagian gagal; jika "
                 "bernilai sangat kecil dibanding elemen lain, pengali m_{ik} menjadi sangat besar sehingga galat pembulatan "
                 "diperbesar. *Partial pivoting* memilih baris dengan elemen terbesar secara mutlak pada kolom k "
                 "(dari baris k ke bawah) lalu menukarnya ke posisi pivot:")
    dh.equation(doc, cnt, A_("eq_pivot"))
    dh.body(doc, "Dengan pivoting setiap pengali memenuhi |m_{ik}| ≤ 1 sehingga pertumbuhan elemen terkendali. Setelah "
                 "matriks menjadi segitiga atas, solusi diperoleh dengan substitusi balik:")
    dh.equation(doc, cnt, A_("eq_back"))
    H(doc, "2.2.3 Dekomposisi LU", 3)
    dh.body(doc, "Dekomposisi LU merekam pengali eliminasi pada matriks segitiga bawah L (diagonal bernilai 1), sedangkan "
                 "hasil eliminasi menjadi U. Dengan pivoting, faktorisasi yang berlaku adalah P A = L U, dengan P matriks "
                 "permutasi baris. Sistem kemudian diselesaikan dalam dua tahap segitiga:")
    dh.equation(doc, cnt, A_("eq_lu"))
    dh.equation(doc, cnt, A_("eq_fwd"))
    dh.body(doc, "Secara aritmetika, Gauss dan LU melakukan operasi yang sama; perbedaannya, LU memisahkan *faktorisasi* "
                 "(mahal) dari *substitusi* (murah) sehingga faktor L dan U dapat dipakai ulang untuk banyak ruas kanan b.")
    H(doc, "2.2.4 Kompleksitas", 3)
    dh.body(doc, "Faktorisasi/eliminasi membutuhkan sekitar n³/3 perkalian dan pembagian, sedangkan satu kali substitusi "
                 "(maju + balik) sekitar n²:")
    dh.equation(doc, cnt, A_("eq_ops"))
    dh.body(doc, "Untuk menghitung invers matriks (n ruas kanan: kolom-kolom matriks identitas), LU memerlukan "
                 "kira-kira n³/3 + n·n² operasi, sedangkan mengulang Eliminasi Gauss penuh sebanyak n kali memerlukan "
                 "kira-kira n·n³/3 operasi.")
    H(doc, "2.2.5 Kondisi matriks dan normalisasi koordinat", 3)
    dh.body(doc, "Bilangan kondisi κ(A) mengukur penguatan galat data oleh masalah. Untuk gangguan kecil pada A dan **b**:")
    dh.equation(doc, cnt, A_("eq_cond"))
    dh.body(doc, "Pada matriks homografi dengan koordinat piksel, kolom ke-7 dan ke-8 berisi hasil kali koordinat "
                 "(−ux, −vx) yang berorde 10^{6}, sedangkan kolom lain berorde 1–10^{3}; ketimpangan skala ini membuat κ(A) "
                 "besar. Hartley (1997) mengusulkan *normalisasi*: koordinat dipusatkan ke titik berat dan diskalakan "
                 "sehingga jarak rata-rata ke pusat bernilai √2. Untuk kumpulan titik pada citra hasil dan foto masing-masing "
                 "dibuat matriks T:")
    dh.equation(doc, cnt, A_("eq_T"), scale=0.8)
    dh.body(doc, "SPL disusun dari koordinat ternormalisasi, menghasilkan Ĥ, lalu dikembalikan ke koordinat piksel:")
    dh.equation(doc, cnt, A_("eq_denorm"))
    H(doc, "2.2.6 Pemetaan balik dan interpolasi bilinear", 3)
    dh.body(doc, "Pemetaan *maju* (menyebar tiap piksel foto ke citra hasil) meninggalkan lubang dan tumpang tindih. Karena itu "
                 "dipakai pemetaan **balik**: untuk setiap piksel hasil (u, v), hitung titik asal (x, y) = H(u, v) pada foto, "
                 "lalu ambil intensitasnya. Karena (x, y) umumnya bukan bilangan bulat, intensitas diaproksimasi dari empat piksel "
                 "tetangga dengan interpolasi bilinear (interpolasi linier pada arah x lalu y):")
    dh.equation(doc, cnt, A_("eq_bilinear"))
    dh.equation(doc, cnt, A_("eq_ab"))
    dh.body(doc, "dengan f_{00}, f_{10}, f_{01}, f_{11} intensitas piksel di (⌊x⌋, ⌊y⌋), (⌊x⌋+1, ⌊y⌋), (⌊x⌋, ⌊y⌋+1), "
                 "(⌊x⌋+1, ⌊y⌋+1). Galat pemotongan interpolasi linier berorde O(Δ²) terhadap jarak sampel. "
                 "Pembanding yang lebih sederhana adalah *nearest neighbor* yang mengambil piksel terdekat (galat O(Δ)).")
    H(doc, "2.2.7 Metrik evaluasi", 3)
    dh.body(doc, "Kualitas citra hasil dibandingkan dengan dokumen asli memakai MSE dan PSNR; kualitas solusi SPL diukur dengan "
                 "norma residual dan galat relatif per-komponen terhadap solusi eksak (dihitung dengan aritmetika pecahan rasional):")
    dh.equation(doc, cnt, A_("eq_mse"))
    dh.equation(doc, cnt, A_("eq_res"))
    H(doc, "2.3 Penelitian atau Penerapan Terkait", 2)
    dh.body(doc, "Homografi dan penyelesaiannya dari korespondensi titik dibahas lengkap oleh Hartley dan Zisserman (2004), "
                 "termasuk algoritma DLT (*Direct Linear Transform*) dan perlunya normalisasi data. Hartley (1997) menunjukkan "
                 "bahwa normalisasi koordinat memperbaiki hasil algoritma berbasis SPL secara drastis. Homografi bidang juga menjadi "
                 "langkah dasar kalibrasi kamera (Zhang, 2000). Pustaka visi komputer OpenCV menyediakan fungsi "
                 "`getPerspectiveTransform` yang, berdasarkan kode sumbernya, menyusun SPL 8×8 yang sama dan menyelesaikannya "
                 "dengan dekomposisi LU; fungsi itu dipakai di sini hanya sebagai pembanding validasi. Aspek numerik Gauss/LU, "
                 "*pivoting*, dan analisis galat mengikuti referensi baku (Golub dan Van Loan, 2013; Trefethen dan Bau, 1997; "
                 "Higham, 2002; Chapra dan Canale, 2015). Pemetaan balik dengan interpolasi diuraikan oleh Wolberg (1990).")


# ================================================================== BAB 3
def bab3(doc, cnt):
    cnt.new_chapter(3)
    H(doc, "BAB 3\nMETODOLOGI", 1)
    H(doc, "3.1 Alur Pengerjaan", 2)
    dh.body(doc, "Gambar 3.1 menunjukkan alur sistem pelurus dokumen. Foto masuk, empat sudut dokumen ditentukan "
                 "(otomatis atau manual) dan divalidasi, SPL 8×8 disusun lalu diselesaikan dengan metode yang dipilih, "
                 "dan matriks H hasilnya dipakai untuk pemetaan balik dengan interpolasi. Bila pivot mendekati nol "
                 "(SPL singular), proses dihentikan dengan pesan kesalahan.")
    dh.figure(doc, cnt, A_("fig_alir"), "Diagram alir sistem rektifikasi perspektif dokumen", width_cm=9.5)
    H(doc, "3.2 Metode Numerik yang Diimplementasikan", 2)
    dh.body(doc, "Pseudo-code inti ditunjukkan berikut; implementasi Python-nya ada di Bab 4.1 dan Lampiran A.", keep_next=True)
    dh.code_block(doc, """\
ALGORITMA 1  Susun SPL 8x8 dari 4 pasang titik
  untuk i = 1..4:
      baris(2i-1) = [u_i, v_i, 1, 0, 0, 0, -u_i*x_i, -v_i*x_i];  b(2i-1) = x_i
      baris(2i)   = [0, 0, 0, u_i, v_i, 1, -u_i*y_i, -v_i*y_i];  b(2i)   = y_i

ALGORITMA 2  Eliminasi Gauss (partial pivoting) + substitusi balik
  untuk k = 1..n-1:
      p = argmax_{i>=k} |A[i,k]|;  jika p != k: tukar baris k dan p (A dan b)
      jika |A[k,k]| <= ambang: GALAT singular
      untuk i = k+1..n:
          m = A[i,k] / A[k,k];  A[i,k:] -= m * A[k,k:];  b[i] -= m * b[k]
  untuk i = n..1:  x[i] = (b[i] - sum_{j>i} A[i,j]*x[j]) / A[i,i]

ALGORITMA 3  Dekomposisi LU (P A = L U) dan penyelesaian
  L = I;  U = A;  perm = [1..n]
  untuk k = 1..n-1:
      pivoting seperti Algoritma 2 (tukar juga perm dan pengali L yang sudah ada)
      untuk i = k+1..n:  L[i,k] = U[i,k]/U[k,k];  U[i,k:] -= L[i,k]*U[k,k:]
  selesaikan:  y = substitusi_maju(L, b[perm]);  x = substitusi_balik(U, y)

ALGORITMA 4  Pemetaan balik dengan interpolasi bilinear
  untuk setiap piksel hasil (u, v):
      (x, y) = ((h11 u + h12 v + h13)/d, (h21 u + h22 v + h23)/d),  d = h31 u + h32 v + 1
      jika (x,y) di luar foto: isi 0
      selain itu:  x0=floor(x), y0=floor(y), a=x-x0, b=y-y0
                   hasil = (1-a)(1-b)f00 + a(1-b)f10 + (1-a)b f01 + a b f11""")
    H(doc, "3.3 Dataset / Citra / Data Uji yang Digunakan", 2)
    dh.body(doc, "Data uji dibangkitkan secara sintetis agar homografi sebenarnya H_{gt} dan dokumen aslinya diketahui. Tiga "
                 "dokumen digambar (halaman A4 dengan teks, tabel, papan catur, dan lingkaran konsentris; struk belanja dengan "
                 "kode batang; kartu fiktif), kemudian diproyeksikan ke foto 3000×2250 piksel memakai model kamera lubang jarum:")
    dh.equation(doc, cnt, A_("eq_kamera"), scale=0.9)
    dh.body(doc, "dengan K matriks intrinsik (f = 2800 piksel), M pemetaan piksel dokumen ke koordinat metrik bidang, dan "
                 "R rotasi bidang dokumen. Jarak kamera dipilih otomatis agar dokumen mengisi kira-kira 62% foto. Pada foto "
                 "ditambahkan latar kayu sintetis, bayangan jatuh, *blur* kamera (σ = 0,8 piksel), dan derau Gauss (σ = 2 "
                 "tingkat keabuan). Seluruh foto dan dokumen aslinya disertakan di folder `data/`.")
    rows = [["a4_tilt35", "Halaman A4 (700×990)", "35° / 12° / 4°", "3000×2250"],
            ["struk_tilt45", "Struk belanja (420×980)", "45° / −10° / −6°", "3000×2250"],
            ["kartu_tilt30", "Kartu fiktif (856×540)", "30° / 15° / 3°", "3000×2250"]]
    dh.table(doc, cnt, "Skenario data uji sintetis", ["Skenario", "Dokumen (piksel)", "Tilt / yaw / roll", "Ukuran foto"], rows,
             widths_cm=[3.2, 4.8, 3.6, 2.4])
    dh.body(doc, "Sudut kemiringan 30°–45° pada spesifikasi tugas dipenuhi oleh ketiga skenario. Untuk eksperimen "
                 "kemiringan (E7), skenario A4 dibangkitkan ulang pada sudut 0°–78°. Catatan: kartu yang dipakai adalah **kartu "
                 "fiktif** dengan data karangan, bukan identitas sebenarnya.")
    H(doc, "3.4 Lingkungan Pengembangan, Tools, dan Library", 2)
    rows = [["Bahasa", "Python 3.14"],
            ["Array & operasi baris", "NumPy 2.5.2 (tanpa `numpy.linalg` di modul utama)"],
            ["Visualisasi", "Matplotlib 3.11.1"],
            ["Berkas citra, sintesis data uji, pembanding validasi", "OpenCV 5.0.0 (`imread/imwrite`, `warpPerspective` untuk membuat foto uji, `getPerspectiveTransform` hanya pembanding), Pillow 12.3.0 (menggambar dokumen uji)"],
            ["Pengujian", "pytest 9.2.0 (33 uji unit)"],
            ["Sistem", "Windows 11, CPU laptop, tanpa GPU"]]
    dh.table(doc, cnt, "Lingkungan dan pustaka", ["Komponen", "Keterangan"], rows, widths_cm=[4.5, 9.5], align_num=False)
    dh.body(doc, "Aturan tugas dipatuhi sebagai berikut. Seluruh algoritma inti (penyusunan SPL, Gauss, LU, substitusi, invers, "
                 "bilangan kondisi, normalisasi, pemetaan balik, interpolasi bilinear/nearest, ambang Otsu, komponen terhubung, "
                 "MSE/PSNR) ditulis sendiri di paket `rektifikasi`. `numpy.linalg.solve` dan `cv2.getPerspectiveTransform` hanya muncul "
                 "di berkas pengujian dan eksperimen sebagai pembanding validasi. Kebenaran dasar untuk galat solusi SPL dihitung dengan "
                 "penyelesai aritmetika pecahan rasional (`fractions.Fraction`) sehingga bebas galat pembulatan.")
    H(doc, "3.5 Rancangan Eksperimen dan Parameter Uji", 2)
    rows = [["E1", "Verifikasi Gauss vs LU vs pembanding", "3 skenario", "residual, galat vs eksak, ‖P A − L U‖"],
            ["E2", "Dengan vs tanpa pivoting", "ε = 1…10^{−8}; float64/float32; urutan sudut", "galat komponen h vs eksak; langkah kegagalan"],
            ["E3", "Kondisi matriks & normalisasi Hartley", "skala resolusi 0,05…16; float64/float32", "κ_{1}(A), galat SPL, galat geometri"],
            ["E4", "Sensitivitas galat sudut (Monte Carlo)", "σ = 0…8 px; 60 percobaan/σ", "PSNR, galat pemetaan titik interior"],
            ["E5", "Nearest vs bilinear", "3 skenario; resolusi foto ÷1, 2, 4, 8", "PSNR, waktu"],
            ["E6", "Biaya komputasi", "n = 4…128; kasus invers", "jumlah operasi, waktu"],
            ["E7", "Sudut kemiringan kamera", "0°, 15°, 30°, 45°, 60°, 70°, 78°", "PSNR, κ_{1}(A), galat sudut otomatis"],
            ["E8", "Deteksi sudut otomatis", "3 skenario", "galat sudut (px), PSNR vs sudut sebenarnya"],
            ["E9", "Kasus degenerat", "titik segaris", "perilaku penyelesai"]]
    dh.table(doc, cnt, "Rancangan eksperimen", ["Kode", "Tujuan", "Parameter yang divariasikan", "Metrik"], rows,
             widths_cm=[1.2, 4.4, 4.4, 4.0], align_num=False)


# ================================================================== BAB 4
def bab4(doc, cnt):
    cnt.new_chapter(4)
    E1, E2, E3, E4, E6, E7, E9 = R["E1"], R["E2"], R["E3"], R["E4"], R["E6"], R["E7"], R["E9"]
    E5, E8 = R["E5_interpolasi"], R["E8_sudut_otomatis"]
    sc = E1["scenes"]
    H(doc, "BAB 4\nHASIL DAN PEMBAHASAN", 1)

    # ------------------------------------------------------------ 4.1
    H(doc, "4.1 Implementasi Kode Program", 2)
    dh.body(doc, "Kode dibagi menjadi modul-modul kecil dalam paket `rektifikasi`: `linsolve.py` (penyelesai SPL), `homography.py` "
                 "(penyusunan sistem dan homografi), `warp.py` (pemetaan balik dan interpolasi), `corners.py` (deteksi sudut), "
                 "`metrics.py`, `exact.py` (pembanding eksak), dan `cli.py`. Lampiran A memuat kode lengkap. Cuplikan kunci (komentar "
                 "penjelas dipertahankan, *docstring* dihilangkan agar ringkas):")
    dh.body(doc, "**(a) Penyusunan A dan b** (Algoritma 1):", indent=False, keep_next=True)
    dh.code_block(doc, src(m_hom.build_system))
    dh.body(doc, "**(b) Eliminasi Gauss dengan partial pivoting** (Algoritma 2). Parameter `pivoting=False` menghasilkan Gauss naif "
                 "untuk eksperimen; `tol` adalah ambang singular relatif.", indent=False, keep_next=True)
    dh.code_block(doc, src(m_ls.gauss_eliminate))
    dh.body(doc, "**(c) Dekomposisi LU dan substitusi** (Algoritma 3):", indent=False, keep_next=True)
    dh.code_block(doc, src(m_ls.lu_decompose) + "\n" + src(m_ls.lu_solve))
    dh.body(doc, "**(d) Interpolasi bilinear** (persamaan 2.16), seluruhnya vektorisasi NumPy:", indent=False, keep_next=True)
    dh.code_block(doc, src(m_warp.sample_bilinear))
    dh.body(doc, "Kode juga dibungkus sebagai antarmuka baris perintah. Contoh: `python scripts/luruskan.py foto.jpg -o hasil.png "
                 "--paper a4` (sudut otomatis) atau dengan `--corners \"x,y x,y x,y x,y\"` (manual); opsi `--method lu|gauss`, "
                 "`--normalize`, `--interp bilinear|nearest`. Tiga puluh tiga uji unit (`tests/`) memeriksa kebenaran Gauss dan LU "
                 "terhadap pembanding, identitas P A = L U, deteksi singularitas, perilaku Gauss naif, homografi, interpolasi bilinear "
                 "(eksak untuk fungsi linier), dan deteksi sudut; seluruhnya lulus.")

    # ------------------------------------------------------------ 4.2
    H(doc, "4.2 Hasil Visualisasi dan Pengujian", 2)
    dh.body(doc, "Gambar 4.1 menunjukkan hasil pelurusan untuk ketiga skenario. Kolom (a) adalah foto miring dengan sudut sebenarnya "
                 "(garis hijau) dan sudut hasil deteksi otomatis (tanda silang merah), kolom (b) hasil pelurusan memakai Dekomposisi LU "
                 "dan interpolasi bilinear dari sudut sebenarnya, dan kolom (c) dokumen aslinya. Garis tabel, lingkaran konsentris, papan "
                 "catur, dan kode batang kembali lurus dan proporsional, sehingga tampak bahwa perspektif berhasil dipulihkan.")
    dh.figure(doc, cnt, G_("fig_hasil_utama"), "Hasil rektifikasi untuk tiga skenario uji: (a) foto miring, (b) hasil pelurusan, "
                                               "(c) dokumen asli", width_cm=13.0)
    L = np.array(E1["L"])
    U = np.array(E1["U"])
    perm = sc["a4_tilt35"]["perm"]
    dh.body(doc, f"Dekomposisi LU untuk SPL skenario A4 ditampilkan strukturnya pada Gambar 4.2 dan angkanya pada Lampiran B. Hasil "
                 f"permutasi baris pivoting adalah P = [{', '.join(str(p + 1) for p in perm)}] (indeks baris A yang dipakai sebagai baris "
                 f"ke-1…8 dari PA). Faktor L berdiagonal 1 dengan pengali berorde ≤ 1 (maksimum |l_{{ij}}| = "
                 f"{num(float(np.max(np.abs(np.tril(L, -1)))), 2)}), sebagai konsekuensi *partial pivoting*. Faktor U segitiga atas; "
                 f"selisih maksimum antara U dari LU dan U dari Eliminasi Gauss adalah {sci(E1['U_gauss_maxdiff'], 1) if E1['U_gauss_maxdiff'] else '0'} "
                 f"(identik, karena urutan pivot sama), dan galat rekonstruksi maks|PA − LU| = {sci(sc['a4_tilt35']['LU_PA_err'], 1)}.")
    dh.figure(doc, cnt, G_("fig_struktur_LU"), "Struktur A, L, dan U (skala logaritmik; elemen nol dikosongkan)", width_cm=13.5)

    # ------------------------------------------------------------ 4.3
    H(doc, "4.3 Perbandingan Metode dan Variasi Parameter", 2)
    H(doc, "4.3.1 Verifikasi Eliminasi Gauss dan Dekomposisi LU (E1)", 3)
    rows = []
    for k, v in sc.items():
        rows.append([k, sci(v["cond1"], 2), sci(v["res_gauss"], 1), sci(v["res_lu"], 1), sci(v["err_gauss_exact"], 1),
                     sci(v["err_lu_exact"], 1), sci(v["err_ref_exact"], 1), sci(v["maxdiff_lu_gauss"], 1) if v["maxdiff_lu_gauss"] else "0"])
    dh.table(doc, cnt, "Perbandingan solusi SPL 8×8 pada tiga skenario (sudut sebenarnya)",
             ["Skenario", "κ_{1}(A)", "‖Ah−b‖_{2} Gauss", "‖Ah−b‖_{2} LU", "Galat komp. Gauss", "Galat komp. LU",
              "Galat komp. `np.linalg.solve`", "maks|h_{G}−h_{LU}|"], rows,
             widths_cm=[2.4, 1.7, 1.7, 1.7, 1.7, 1.7, 1.9, 1.7], size=8.5,
             note="Galat komponen = maks_{i}|h_{i}−h^{*}_{i}|/|h^{*}_{i}| terhadap solusi eksak aritmetika pecahan. np.linalg.solve hanya pembanding.")
    dh.body(doc, f"Kedua metode memberikan solusi yang praktis identik: selisih maksimum komponen h paling besar "
                 f"{sci(max(v['maxdiff_lu_gauss'] for v in sc.values()), 1)}, residual ‖Ah−b‖_{{2}} berorde 10^{{−13}} (residual relatif "
                 f"≈ 10^{{−16}}, setara ε_{{mesin}}), dan galat komponen terhadap solusi eksak berorde 10^{{−15}}, sama dengan pembanding `numpy.linalg.solve`. "
                 f"Matriks H hasil juga sama dengan H_{{gt}} hingga ketelitian mesin (galat relatif norma ≤ {sci(max(v['relH_lu_vs_gt'] for v in sc.values()), 0)}) dan "
                 f"cocok dengan `cv2.getPerspectiveTransform` hingga ≈ {sci(max(v['relH_lu_vs_cv'] for v in sc.values()), 0)} (OpenCV memakai input float32). "
                 f"Gauss dan LU melakukan aritmetika yang sama persis, sehingga perbedaan hanya muncul dari urutan pembulatan.")
    dh.body(doc, f"Perlu dicatat bahwa κ_{{1}}(A) ≈ {sci(float(np.mean([v['cond1'] for v in sc.values()])), 1)} tampak besar, tetapi galat solusi "
                 f"tetap sekitar 10^{{−15}}. Hal ini dibahas lebih lanjut di 4.3.3.")

    H(doc, "4.3.2 Eliminasi Gauss naif versus partial pivoting (E2)", 3)
    st = E2["structural"]
    steps0 = {k: v["asli"]["gauss_naive"]["step"] for k, v in st.items()}
    steps1 = {k: v["geser1"]["gauss_naive"]["step"] for k, v in st.items()}
    rows = []
    for k in st:
        rows.append([k, f"gagal di pivot ke-{steps0[k] + 1}", f"gagal di pivot ke-{steps1[k] + 1}", "berhasil", "berhasil"])
    dh.table(doc, cnt, "Gauss/LU naif pada penataan baris baku (selang-seling x_{i}, y_{i})",
             ["Skenario", "Naif, sudut target asli (0,0)…", "Naif, target digeser +1 px", "Pivoting, asli", "Pivoting, digeser"],
             rows, widths_cm=[2.6, 3.2, 3.2, 2.5, 2.5], size=9.5,
             note="Hasil sama untuk Gauss naif dan LU tanpa pivoting. Nomor pivot dihitung mulai 1.")
    dh.body(doc, "**Gauss naif gagal total pada penataan baris baku.** Pada sudut target (0, 0), baris pertama A hanya berisi satu "
                 "elemen tak nol di kolom 3 sehingga pivot pertama bernilai nol. Menggeser persegi target sejauh 1 piksel (sehingga tidak ada "
                 "koordinat nol) hanya menunda kegagalan: baris ke-2 (persamaan-y titik 1) selalu berbentuk [0, 0, 0, u₁, v₁, 1, …], "
                 "sehingga elemen a₂₂ = 0 dan pivot kedua selalu nol, apa pun koordinatnya. Jadi untuk SPL homografi dengan penataan baku, "
                 "*pivoting bukan sekadar perbaikan akurasi melainkan syarat agar metode dapat berjalan*.")
    dh.body(doc, "Agar kondisi \"pivot kecil\" yang diminta soal tetap dapat diamati, baris-baris A ditata ulang menjadi blok "
                 "[x₁, x₂, x₃, y₁, y₂, y₃, x₄, y₄] (hanya urutan persamaan yang berubah; solusi tetap sama). Pada penataan ini Gauss naif tidak runtuh "
                 "seketika kecuali koordinat u titik pertama nol. Persegi target digeser ε sehingga pivot pertama tepat ε, dan galat solusi "
                 "dibandingkan dengan solusi eksak (Gambar 4.3).")
    dh.figure(doc, cnt, G_("fig_pivoting_eps"), "Galat solusi h terhadap pivot awal ε untuk Gauss/LU naif dan dengan pivoting "
                                                "(kiri float64, kanan float32)", width_cm=13.8)
    s64, s32 = E2["sweep"]["float64"], E2["sweep"]["float32"]
    rows = []
    for a, b in zip(s64, s32):
        rows.append([f"{a['eps']:g}", sci(a["gauss_naive"]["err"], 1), sci(a["gauss"]["err"], 1), sci(b["gauss_naive"]["err"], 1),
                     sci(b["gauss"]["err"], 1), sci(a["cond1"], 1)])
    dh.table(doc, cnt, "Galat komponen solusi h (terhadap solusi eksak) untuk berbagai pivot awal ε",
             ["ε (px)", "Naif, float64", "Pivoting, float64", "Naif, float32", "Pivoting, float32", "κ_{1}(A)"], rows,
             widths_cm=[1.8, 2.5, 2.5, 2.5, 2.5, 2.2], size=9.5,
             note="LU tanpa/dengan pivoting memberikan angka berorde sama dengan Gauss naif/pivoting (lihat Gambar 4.3).")
    e1, e8 = s64[0]["gauss_naive"]["err"], s64[-1]["gauss_naive"]["err"]
    f1, f3 = s32[0]["gauss_naive"]["err"], s32[3]["gauss_naive"]["err"]
    dh.body(doc, f"Pada float64, galat Gauss naif tumbuh dari {sci(e1, 1)} (ε = 1) menjadi {sci(e8, 1)} (ε = 10^{{−8}}), yaitu naik "
                 f"kira-kira sebanding 1/ε, sesuai teori: pengali m = a_{{ik}}/ε berukuran ~1/ε memperbesar galat pembulatan. Sebaliknya galat "
                 f"dengan *pivoting* tetap sekitar 10^{{−15}} untuk semua ε. Bilangan kondisi κ_{{1}}(A) tidak berubah (≈ {sci(s64[0]['cond1'], 1)}), "
                 f"sehingga lonjakan galat berasal dari **ketidakstabilan algoritma naif**, bukan dari masalahnya. Pada float32 dampaknya "
                 f"dramatis: galat naif sudah {sci(f1, 1)} pada ε = 1 dan mencapai {num(f3, 2)} (galat 93%) pada ε = 10^{{−3}}, artinya solusi tidak berguna, "
                 f"sedangkan *pivoting* tetap sekitar 10^{{−7}}, yaitu orde ε_{{mesin}} float32.")
    od = E2["orders"]
    rows = []
    for o in od:
        def cell(m):
            return f"gagal (pivot ke-{o[m]['step'] + 1})" if not o[m]["ok"] else sci(o[m]["err"], 1)
        rows.append([o["label"], cell("gauss_naive"), cell("gauss"), cell("lu_naive"), cell("lu")])
    dh.table(doc, cnt, "Pengaruh urutan titik (sudut target pertama) pada penataan blok; ε = 0",
             ["Sudut target pertama", "Gauss naif", "Gauss + pivoting", "LU tanpa pivoting", "LU + pivoting"], rows,
             widths_cm=[3.0, 2.9, 2.9, 2.9, 2.9], size=9.5)
    dh.body(doc, "Tabel 4.4 menegaskan bahwa hasil metode naif bergantung pada urutan titik yang kebetulan dipilih pengguna: dua dari empat "
                 "urutan (yang diawali koordinat u = 0) gagal total. Dengan *pivoting* hasil tidak bergantung pada urutan.")

    H(doc, "4.3.3 Kondisi matriks, skala koordinat, dan normalisasi (E3)", 3)
    dh.figure(doc, cnt, G_("fig_kondisi_skala"), "Pengaruh skala koordinat dan normalisasi Hartley pada κ_{1}(A), galat solusi SPL, dan "
                                                 "galat geometri akhir", width_cm=14.0)
    r1 = [r for r in E3["rows"] if r["scale"] == 1][0]
    ra, rb = E3["rows"][0], E3["rows"][-1]
    dh.body(doc, f"Bilangan kondisi A dengan koordinat piksel tumbuh sebanding kuadrat skala resolusi, dari {sci(ra['raw']['cond1'], 1)} (skala 0,05) "
                 f"hingga {sci(rb['raw']['cond1'], 1)} (skala 16), karena kolom −ux dan −vx tumbuh berorde s². Normalisasi Hartley menjadikan "
                 f"κ_{{1}}(A) konstan ≈ {num(r1['norm']['cond1'], 1)}, turun sekitar {sci(r1['raw']['cond1'] / r1['norm']['cond1'], 0)} kali pada skala 1. "
                 f"Namun, **galat solusi tidak mengikuti κ**: pada float64 galat komponen tetap ≈ {sci(r1['raw']['float64']['err_h'], 0)} (tanpa normalisasi) "
                 f"dan {sci(r1['norm']['float64']['err_h'], 0)} (dengan normalisasi); pada float32 ≈ {sci(r1['raw']['float32']['err_h'], 0)} dan "
                 f"{sci(r1['norm']['float32']['err_h'], 0)}. Galat pemetaan titik interior akhir hanya {sci(r1['raw']['float64']['grid_err_px'], 0)} px (float64) "
                 f"dan {sci(r1['raw']['float32']['grid_err_px'], 0)} px (float32), jauh di bawah satu piksel.")
    dh.body(doc, "Penjelasannya: κ(A) adalah batas atas yang pesimistik. Besarnya κ di sini terutama berasal dari *ketimpangan skala kolom* "
                 "(kolom bergantung hasil kali koordinat vs kolom konstan), bukan dari hampir-singularnya matriks. Eliminasi Gauss dengan *pivoting* "
                 "dan galat relatif per komponen tidak terpengaruh oleh skala kolom semacam itu. Maka normalisasi bermanfaat sebagai praktik baku "
                 "(rapi, κ kecil, aman untuk presisi rendah atau sistem yang lebih besar), tetapi untuk SPL 8×8 pada float64 manfaat akurasinya tidak "
                 "terukur. Kesimpulan ini diperoleh dari eksperimen dan sengaja tidak dilebih-lebihkan.")

    H(doc, "4.3.4 Interpolasi: nearest neighbor versus bilinear (E5)", 3)
    rows = []
    for k, v in E5.items():
        if k == "resolusi":
            continue
        rows.append([k, num(v["gt_nearest"]["psnr"], 2), num(v["gt_bilinear"]["psnr"], 2),
                     f"+{num(v['gt_bilinear']['psnr'] - v['gt_nearest']['psnr'], 2)}",
                     num(v["gt_nearest"]["time_s"], 2), num(v["gt_bilinear"]["time_s"], 2)])
    dh.table(doc, cnt, "PSNR hasil pelurusan terhadap dokumen asli (sudut sebenarnya)",
             ["Skenario", "PSNR nearest (dB)", "PSNR bilinear (dB)", "Selisih (dB)", "Waktu nearest (s)", "Waktu bilinear (s)"], rows,
             widths_cm=[2.8, 2.4, 2.4, 2.0, 2.2, 2.2], size=9.5)
    rows = [[f"÷{r['f']}", f"{r['photo_size'][0]}×{r['photo_size'][1]}", num(r["nearest"], 2), num(r["bilinear"], 2),
             f"+{num(r['bilinear'] - r['nearest'], 2)}"] for r in E5["resolusi"]]
    dh.table(doc, cnt, "Pengaruh resolusi foto pada interpolasi (skenario a4_tilt35)",
             ["Reduksi foto", "Ukuran foto", "PSNR nearest (dB)", "PSNR bilinear (dB)", "Selisih (dB)"], rows,
             widths_cm=[2.4, 3.0, 3.0, 3.0, 2.4], size=9.5)
    dh.figure(doc, cnt, G_("fig_interpolasi_crop"), "Perbesaran teks setelah pelurusan: dokumen asli, nearest neighbor, dan bilinear", width_cm=13.5)
    dh.body(doc, "Bilinear konsisten lebih baik daripada *nearest neighbor* pada semua skenario dan resolusi, tetapi selisihnya kecil "
                 "(≈ 0,1–0,4 dB) karena foto uji beresolusi tinggi (setiap piksel hasil berasal dari kira-kira satu piksel foto) dan konten berupa "
                 "teks kontras tinggi. Perbaikannya terlihat pada tepi huruf yang lebih halus (Gambar 4.5) dan pada foto beresolusi rendah, "
                 "meski besarnya tetap terbatas karena pada ÷8 informasi yang hilang bukan lagi persoalan interpolasi. Harga yang dibayar "
                 "adalah waktu ≈ 3–4 kali lebih lama (bobot empat tetangga).")

    H(doc, "4.3.5 Kemiringan kamera (E7)", 3)
    dh.figure(doc, cnt, G_("fig_tilt"), "PSNR dan κ_{1}(A) terhadap sudut kemiringan kamera", width_cm=13.5)
    rows = [[f"{r['tilt']}°", num(r["far_near_edge_ratio"], 2), num(r["psnr_gt"], 2), sci(r["cond1"], 2),
             num(r["corner_err_auto"], 1) if r["corner_err_auto"] is not None else "-",
             num(r["psnr_auto"], 2) if r["psnr_auto"] is not None else "-"] for r in E7["rows"]]
    dh.table(doc, cnt, "Pengaruh sudut kemiringan kamera (skenario A4)",
             ["Tilt", "Rasio sisi atas/bawah", "PSNR sudut sebenarnya (dB)", "κ_{1}(A)", "Galat sudut otomatis (px)", "PSNR sudut otomatis (dB)"],
             rows, widths_cm=[1.4, 2.4, 2.6, 2.2, 2.8, 2.6], size=9)
    dh.body(doc, "Dengan sudut sebenarnya, PSNR hampir konstan (≈ 22 dB) sampai 45° lalu turun menjadi "
                 f"{num(E7['rows'][-2]['psnr_gt'], 1)} dB (70°) dan {num(E7['rows'][-1]['psnr_gt'], 1)} dB (78°). Penurunan ini berasal dari "
                 "hilangnya resolusi (*foreshortening*: kertas yang sangat miring hanya menempati sedikit piksel pada arah tegak), bukan dari "
                 "kesalahan SPL, karena H tetap dipulihkan eksak. κ_{1}(A) praktis tidak berubah terhadap kemiringan. Pada sudut otomatis, galat "
                 "deteksi sudut meningkat tajam pada kemiringan ekstrem (13 px pada 70° dan sekitar 200 px pada 78°), dan PSNR jatuh menjadi 3,9 dB. "
                 "Untuk kemiringan di atas sekitar 60° disarankan memakai sudut manual.")

    H(doc, "4.3.6 Biaya komputasi: Gauss versus LU (E6)", 3)
    rows = []
    for r in E6["rows"]:
        rows.append([r["n"], r["gauss_muldiv"], r["lu_factor_muldiv"], r["lu_solve_muldiv"], num(r["theory_n3_3"], 0),
                     r["inv_gauss_flops"] if r["inv_gauss_flops"] is not None else "-",
                     r["inv_lu_flops"] if r["inv_lu_flops"] is not None else "-"])
    dh.table(doc, cnt, "Operasi aritmetika terukur (penghitung operasi pada kode)",
             ["n", "Gauss: kali/bagi (1 ruas kanan)", "LU: faktorisasi", "LU: 1× substitusi", "n³/3 (teori)", "Invers via n× Gauss (flop)",
              "Invers via 1× LU (flop)"], rows, widths_cm=[1.1, 2.6, 2.1, 2.1, 1.9, 2.4, 2.2], size=9)
    dh.figure(doc, cnt, G_("fig_kompleksitas"), "Jumlah operasi terukur terhadap teori n³/3 dan n² (kiri); biaya invers Gauss vs LU (kanan)", width_cm=13.5)
    n8 = E6["n8"]
    dh.body(doc, f"Jumlah operasi terukur sangat sesuai teori. Faktorisasi LU memerlukan tepat (n³ − n)/3 perkalian/pembagian (n = 8: "
                 f"{n8['lu_factor_muldiv']}, n = 16: {E6['rows'][2]['lu_factor_muldiv']}) dan satu substitusi tepat n² (n = 8: {n8['lu_solve_muldiv']}). "
                 f"Satu kali Eliminasi Gauss sama dengan faktorisasi ditambah substitusi ({n8['gauss_solve_muldiv']} = {n8['lu_factor_muldiv']} + {n8['lu_solve_muldiv']} untuk n = 8). "
                 f"Keunggulan LU baru muncul pada banyak ruas kanan: untuk invers 8×8 diperlukan {n8['inv_lu_flops']} flop (LU) versus {n8['inv_gauss_flops']} flop "
                 f"(8× Gauss), yaitu {num(n8['inv_gauss_flops'] / n8['inv_lu_flops'], 1)} kali lebih hemat; pada n = 64 selisihnya "
                 f"{num(E6['rows'][4]['inv_gauss_flops'] / E6['rows'][4]['inv_lu_flops'], 1)} kali. Invers ini dipakai untuk menghitung κ_{{1}}(A) (ditulis sendiri, memakai LU).")
    dh.body(doc, "Pada alur utama, matriks A bergantung pada koordinat foto sehingga setiap foto memerlukan faktorisasi baru; LU tidak "
                 f"memberi penghematan di sana (keduanya {n8['gauss_solve_flops']} flop). Meski begitu, biaya SPL itu hanya sekitar satu milidetik, sedangkan "
                 f"pemetaan balik ke citra 700×990 memerlukan {num(E5['a4_tilt35']['gt_bilinear']['time_s'], 2)} s, tiga orde lebih besar. "
                 "Jadi kinerja program ditentukan oleh warping (O(W·H)), bukan oleh pemilihan Gauss atau LU.")

    # ------------------------------------------------------------ 4.4
    H(doc, "4.4 Analisis Galat (Error Analysis) dan Kinerja Komputasi", 2)
    H(doc, "4.4.1 Perambatan galat penentuan sudut (E4)", 3)
    dh.figure(doc, cnt, G_("fig_noise_sudut"), "Pengaruh galat penentuan sudut (Monte Carlo, 60 percobaan per σ)", width_cm=13.5)
    rows = [[num(r["sigma"], 1), f"{num(r['psnr_mean'], 2)} ± {num(r['psnr_std'], 2)}",
             f"{num(r['grid_err_mean'], 2)} ± {num(r['grid_err_std'], 2)}", sci(r["cond_mean"], 2)] for r in E4["rows"]]
    dh.table(doc, cnt, "Hasil Monte Carlo: sudut foto diganggu derau Gauss σ piksel",
             ["σ (px)", "PSNR (dB)", "Galat pemetaan titik interior (px)", "rerata κ_{1}(A)"], rows, widths_cm=[2.0, 3.6, 4.6, 3.0], size=9.5)
    dh.body(doc, "Galat penentuan sudut diteruskan hampir satu-banding-satu ke seluruh dokumen: galat pemetaan rata-rata sekitar "
                 f"{num(E4['rows'][2]['grid_err_mean'] / E4['rows'][2]['sigma'], 2)}σ untuk σ = 1 dan {num(E4['rows'][-1]['grid_err_mean'] / E4['rows'][-1]['sigma'], 2)}σ untuk σ = 8. "
                 f"PSNR turun dari {num(E4['rows'][0]['psnr_mean'], 1)} dB (sudut tepat) menjadi {num(E4['rows'][2]['psnr_mean'], 1)} dB pada σ = 1 px dan "
                 f"{num(E4['rows'][3]['psnr_mean'], 1)} dB pada σ = 2 px. Rerata κ_{{1}}(A) tidak berubah oleh derau. Jadi sumber galat dominan adalah "
                 "**ketelitian sudut masukan**, bukan arithmetika penyelesai SPL (yang hanya menyumbang ≈ 10^{−13} px, lihat 4.3.3).")
    H(doc, "4.4.2 Deteksi sudut otomatis (E8)", 3)
    rows = []
    for k, v in E8.items():
        pp = E5[k]
        rows.append([k, num(v["corner_err_px"], 2), num(max(v["per_corner_err"]), 1), num(v["detect_time_s"], 2),
                     num(pp["gt_bilinear"]["psnr"], 2), num(pp["auto_bilinear"]["psnr"], 2)])
    dh.table(doc, cnt, "Deteksi sudut otomatis dibanding sudut sebenarnya (foto 3000×2250)",
             ["Skenario", "Galat sudut rerata (px)", "Galat sudut maks (px)", "Waktu deteksi (s)", "PSNR sudut sebenarnya (dB)", "PSNR sudut otomatis (dB)"],
             rows, widths_cm=[2.6, 2.3, 2.3, 2.1, 2.5, 2.3], size=9)
    drops = [E5[k]["gt_bilinear"]["psnr"] - E5[k]["auto_bilinear"]["psnr"] for k in E8]
    dmin, dmax = num(min(drops), 1), num(max(drops), 1)
    dh.body(doc, "Deteksi otomatis menemukan keempat sudut dengan galat rata-rata 2–3 piksel pada foto selebar 3000 piksel (≈ 0,1%), dalam "
                 f"kurang dari satu detik. Meski kecil, galat tersebut berpengaruh: PSNR turun {dmin}–{dmax} dB dibanding sudut sebenarnya, sesuai dengan hasil "
                 "Monte Carlo untuk σ ≈ 2–3 px (4.4.1). Artinya, kualitas akhir aplikasi dibatasi oleh deteksi sudut; penyempurnaan sub-piksel "
                 "pada sudut akan lebih bermanfaat daripada mengganti metode penyelesai SPL.")
    H(doc, "4.4.3 Kasus degenerat (E9)", 3)
    dh.body(doc, f"Empat titik foto yang semuanya segaris menghasilkan matriks singular: penyelesai melaporkan \"{E9['empat_titik_segaris']}\" "
                 "dan program berhenti dengan pesan kesalahan. Kasus yang lebih halus adalah **tiga** titik segaris: SPL 8×8 tetap dapat "
                 f"diselesaikan tanpa galat, tetapi H yang dihasilkan singular (det H = {sci(E9['tiga_titik_segaris_detH_rel'], 0) if E9['tiga_titik_segaris_detH_rel'] else '0'} "
                 "tepat) sehingga tidak berguna. Kasus ini ditangkap oleh pemeriksaan geometri `validate_corners` sebelum SPL dipecahkan "
                 f"(\"{E9['validate_tiga_segaris']}\"). Pemeriksaan semacam ini perlu di luar penyelesai, karena singularitas H tidak selalu terlihat sebagai pivot nol.")

    # ------------------------------------------------------------ 4.5
    H(doc, "4.5 Pembahasan Mendalam", 2)
    dh.body(doc, "**Menjawab rumusan masalah 1 (penyusunan SPL).** Setiap pasangan titik menyumbang dua baris A dan dua elemen b "
                 "(persamaan 2.4 dan 2.5), sehingga empat sudut menghasilkan A 8×8 yang jarang (Gambar 4.2). Penyusunan ini hanya berupa "
                 "pengisian koefisien; seluruh persoalan dalam rektifikasi perspektif akhirnya adalah menyelesaikan A**h** = **b** dengan andal. "
                 "H yang diperoleh cocok dengan H_{gt} hingga ketelitian mesin, sehingga formulasi dan implementasinya benar.")
    dh.body(doc, "**Menjawab rumusan masalah 2 (Gauss dan LU).** Keduanya diimplementasikan dari dasar dan memberikan solusi identik "
                 "(selisih ≤ 10^{−15}) dengan residual ≈ ε_{mesin}. Aritmetika keduanya sama; yang berbeda adalah organisasi hasil. Gauss cocok bila "
                 "satu ruas kanan, LU bila banyak ruas kanan (invers: 2,7× lebih hemat pada n = 8 dan 16,7× pada n = 64). Pada kasus utama (satu ruas "
                 "kanan per foto) keduanya setara, dan waktu SPL dapat diabaikan terhadap waktu warping.")
    dh.body(doc, "**Menjawab rumusan masalah 3 (naif vs pivoting).** Temuan paling penting eksperimen ini ada dua. Pertama, pada penataan baris baku, "
                 "Gauss naif **gagal pada semua kondisi** karena struktur blok A menaruh nol pada posisi pivot (pivot ke-1 untuk sudut (0,0), pivot ke-2 "
                 "untuk yang lain); pivoting wajib. Kedua, bila penataan baris diubah agar naif dapat berjalan, galatnya tumbuh ≈ 1/ε ketika pivot "
                 "mengecil, sedangkan pivoting menjaga galat di ≈ ε_{mesin} tanpa bergantung pada ε. Karena κ(A) sama pada kedua metode, perbedaan itu murni "
                 "perbedaan kestabilan algoritma. Pada float32 naif menghasilkan galat orde 1 pada ε = 10^{−3}; sebagai catatan, pada float64 ketidakstabilan "
                 "ini baru kentara pada pivot sangat kecil, sehingga pada koordinat piksel \"normal\" bahayanya sering tak terlihat bila implementasi naif kebetulan lolos.")
    dh.body(doc, "**Hubungan dengan teori numerik.** Orde konvergensi tidak relevan pada metode langsung, tetapi tiga ramalan teori terkonfirmasi: (i) "
                 "jumlah operasi n³/3 dan n² cocok persis dengan penghitung operasi; (ii) galat Gauss naif tumbuh seiring pengali yang membesar, dan "
                 "pivoting membatasi |m_{ik}| ≤ 1; (iii) galat data (sudut) diteruskan ke solusi sesuai sensitivitas masalah, bukan sesuai bilangan kondisi A secara literal, "
                 "yang ternyata pesimistik di sini.")
    dh.body(doc, "**Keterbatasan.** (1) Evaluasi kuantitatif memakai data sintetis; foto nyata mengandung derau, bayangan, dan tepi kertas melengkung yang "
                 "tidak dimodelkan. (2) Rasio ukuran hasil harus diberikan atau diperkirakan. (3) PSNR absolut (≈ 22–28 dB) rendah karena dokumen uji berisi "
                 "detail halus dan foto sudah *blur*/derau; yang bermakna adalah selisih antar metode pada data yang sama. (4) Deteksi sudut sederhana dan gagal "
                 "pada kemiringan ekstrem atau latar tidak seragam. (5) Waktu diukur pada satu mesin tanpa pengulangan statistik yang ketat untuk waktu warping.")


# ================================================================== BAB 5
def bab5(doc, cnt):
    cnt.new_chapter(5)
    E1, E2, E4, E6 = R["E1"], R["E2"], R["E4"], R["E6"]
    H(doc, "BAB 5\nKESIMPULAN DAN SARAN", 1)
    H(doc, "5.1 Kesimpulan", 2)
    dh.bullets(doc, [
        "**Penyusunan SPL.** Empat pasang titik sudut menghasilkan SPL 8×8 A**h** = **b** yang jarang, setelah persamaan proyektif rasional "
        "dilinearkan dengan perkalian silang penyebut. Solusi **h** membentuk H yang cocok dengan homografi sebenarnya hingga ketelitian mesin pada tiga skenario uji.",
        f"**Implementasi.** Eliminasi Gauss dengan *partial pivoting* dan Dekomposisi LU (PA = LU) berhasil diimplementasikan dari dasar tanpa penyelesai instan. "
        f"Keduanya memberikan solusi identik (selisih ≤ {sci(max(v['maxdiff_lu_gauss'] for v in E1['scenes'].values()), 0)}) dengan residual relatif ≈ 10^{{−16}}. "
        f"Jumlah operasi terukur sesuai teori: (n³−n)/3 untuk faktorisasi dan n² untuk substitusi. LU unggul bila ada banyak ruas kanan "
        f"(invers 8×8: {num(E6['n8']['inv_gauss_flops'] / E6['n8']['inv_lu_flops'], 1)}× lebih hemat), tetapi setara dengan Gauss untuk satu SPL per foto.",
        "**Stabilitas.** Gauss/LU naif gagal total pada SPL homografi dengan penataan baris baku (pivot nol pada langkah ke-1 atau ke-2). Pada penataan yang "
        "memungkinkan naif berjalan, galatnya tumbuh ≈ 1/ε saat pivot awal ε mengecil (10^{−12} → 5×10^{−5} untuk ε = 1 → 10^{−8} pada float64; "
        "orde 1 pada float32), sedangkan *partial pivoting* menjaga galat ≈ ε_{mesin}. *Pivoting* karenanya wajib, bukan opsional.",
        f"**Sumber galat dominan.** Galat penentuan sudut diteruskan hampir 1:1 ke seluruh dokumen (≈ 1,0σ) dan menurunkan PSNR dari "
        f"{num(E4['rows'][0]['psnr_mean'], 1)} dB menjadi {num(E4['rows'][3]['psnr_mean'], 1)} dB pada σ = 2 px, sedangkan galat aritmetika SPL ≈ 10^{{−13}} piksel. "
        "Bilangan kondisi κ(A) besar (≈ 10^{6}) bersifat pesimistik dan tidak memprediksi galat sebenarnya; normalisasi Hartley menurunkannya menjadi ≈ 13 tanpa perbaikan akurasi yang terukur pada float64.",
        "**Sistem pelurus.** Program menghasilkan dokumen tegak otomatis (deteksi sudut < 1 detik, galat 2–3 px) dan manual, dengan interpolasi bilinear yang "
        "konsisten sedikit lebih baik daripada *nearest neighbor* (+0,1–0,4 dB) pada biaya waktu 3–4×. Hasil menurun pada kemiringan ekstrem (> 60°) akibat hilangnya resolusi "
        "dan kegagalan deteksi otomatis.",
    ], numbered=True)
    H(doc, "5.2 Saran", 2)
    dh.bullets(doc, [
        "Tingkatkan ketelitian sudut: penyempurnaan sub-piksel (misalnya mencocokkan garis sisi kertas) atau deteksi tepi lalu perpotongan garis, karena "
        "ini terbukti sumber galat utama.",
        "Gunakan lebih dari empat titik (mis. titik-titik pada garis tepi atau penanda) dengan penyelesaian kuadrat terkecil (persamaan normal atau QR) "
        "agar lebih tahan derau; ini menghubungkan topik SPL dengan regresi.",
        "Pulihkan rasio panjang-lebar dokumen secara otomatis dari model kamera (mis. dari titik hilang dan panjang fokus) alih-alih meminta pengguna.",
        "Uji pada foto nyata (beragam latar, pencahayaan, kertas melengkung) dan tambahkan koreksi distorsi lensa (Topik 1) sebelum rektifikasi.",
        "Pertimbangkan interpolasi yang lebih tinggi (bikubik) dan penapis anti-aliasing saat foto jauh lebih besar dari hasil, serta paralelisasi/GPU untuk warping.",
    ], numbered=True)


# ================================================================== DAFTAR PUSTAKA & LAMPIRAN
PUSTAKA = [
    "Chapra, S. C., & Canale, R. P. (2015). *Numerical Methods for Engineers* (7th ed.). McGraw-Hill Education.",
    "Golub, G. H., & Van Loan, C. F. (2013). *Matrix Computations* (4th ed.). Johns Hopkins University Press.",
    "Gonzalez, R. C., & Woods, R. E. (2018). *Digital Image Processing* (4th ed.). Pearson.",
    "Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature, 585*, 357–362.",
    "Hartley, R. I. (1997). In defense of the eight-point algorithm. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 19*(6), 580–593.",
    "Hartley, R., & Zisserman, A. (2004). *Multiple View Geometry in Computer Vision* (2nd ed.). Cambridge University Press.",
    "Higham, N. J. (2002). *Accuracy and Stability of Numerical Algorithms* (2nd ed.). Society for Industrial and Applied Mathematics.",
    "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95.",
    "Otsu, N. (1979). A threshold selection method from gray-level histograms. *IEEE Transactions on Systems, Man, and Cybernetics, 9*(1), 62–66.",
    "Trefethen, L. N., & Bau, D. (1997). *Numerical Linear Algebra*. Society for Industrial and Applied Mathematics.",
    "Wolberg, G. (1990). *Digital Image Warping*. IEEE Computer Society Press.",
    "Zhang, Z. (2000). A flexible new technique for camera calibration. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 22*(11), 1330–1334.",
]


def pustaka(doc):
    H(doc, "DAFTAR PUSTAKA", 1)
    for t in PUSTAKA:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        dh.add_runs(p, t)


def lampiran_a(doc):
    H(doc, "LAMPIRAN A\nKODE SUMBER LENGKAP", 1)
    dh.body(doc, "Berikut kode lengkap modul inti paket `rektifikasi` (tanpa berkas pembangkit data uji `synth.py` dan skrip "
                 "eksperimen `scripts/jalankan_eksperimen.py` yang tersedia di folder proyek).", indent=False)
    for name in ["linsolve", "homography", "warp", "corners", "metrics", "exact", "cli"]:
        H(doc, f"A.{['linsolve','homography','warp','corners','metrics','exact','cli'].index(name) + 1} rektifikasi/{name}.py", 2)
        code = open(os.path.join(ROOT, "rektifikasi", f"{name}.py"), encoding="utf8").read()
        dh.code_block(doc, code, size=7)


def lampiran_b(doc, cnt):
    cnt.new_chapter("B")
    H(doc, "LAMPIRAN B\nDATA UJI DAN HASIL TAMBAHAN", 1)
    E1 = R["E1"]
    H(doc, "B.1 Sistem A h = b pada skenario a4_tilt35", 2)
    A = np.array(E1["A"])
    b = np.array(E1["b"])
    hh = np.array(E1["h_lu"])
    hdr = ["Baris"] + [f"k{j + 1}" for j in range(8)] + ["b"]
    rows = [[i + 1] + [f"{A[i, j]:.4g}" for j in range(8)] + [f"{b[i]:.5g}"] for i in range(8)]
    dh.table(doc, cnt, "Matriks A dan vektor b (kolom k1…k8 = koefisien h₁₁, h₁₂, h₁₃, h₂₁, h₂₂, h₂₃, h₃₁, h₃₂)", hdr, rows, size=7.5,
             widths_cm=[1.0] + [1.25] * 8 + [1.5])
    rows = [[nm, f"{v:.10g}"] for nm, v in zip(["h₁₁", "h₁₂", "h₁₃", "h₂₁", "h₂₂", "h₂₃", "h₃₁", "h₃₂"], hh)]
    dh.table(doc, cnt, "Solusi h (Dekomposisi LU; identik dengan Eliminasi Gauss)", ["Parameter", "Nilai"], rows, widths_cm=[3.0, 5.0], size=9.5)
    H(doc, "B.2 Faktor L dan U", 2)
    L = np.array(E1["L"])
    U = np.array(E1["U"])
    hdr = ["Baris"] + [f"k{j + 1}" for j in range(8)]
    rows = [[i + 1] + [("0" if L[i, j] == 0 else f"{L[i, j]:.4g}") for j in range(8)] for i in range(8)]
    dh.table(doc, cnt, "Matriks L (segitiga bawah, diagonal 1)", hdr, rows, size=8, widths_cm=[1.2] + [1.6] * 8)
    rows = [[i + 1] + [("0" if U[i, j] == 0 else f"{U[i, j]:.4g}") for j in range(8)] for i in range(8)]
    dh.table(doc, cnt, "Matriks U (segitiga atas)", hdr, rows, size=8, widths_cm=[1.2] + [1.6] * 8)
    dh.body(doc, f"Permutasi baris: P = [{', '.join(str(p + 1) for p in E1['scenes']['a4_tilt35']['perm'])}]. "
                 f"Jumlah pertukaran baris pada eliminasi: {E1['gauss_swaps']}.", indent=False)
    H(doc, "B.3 Kasus degenerat dan berkas proyek", 2)
    dh.body(doc, "Berkas di folder proyek: `data/` (foto uji `foto_*.jpg`, dokumen asli `dokumen_asli_*.png`, `H_gt_*.npy`), `hasil/hasil.json` "
                 "(seluruh angka eksperimen), `hasil/gambar/` (seluruh grafik), `tests/` (uji unit), `scripts/luruskan.py` (CLI), dan "
                 "`scripts/jalankan_eksperimen.py` (menjalankan ulang E1–E9). Perintah: `python -m pytest tests`, "
                 "`python scripts/jalankan_eksperimen.py`, `python laporan/bangun_laporan.py`.", indent=False)
