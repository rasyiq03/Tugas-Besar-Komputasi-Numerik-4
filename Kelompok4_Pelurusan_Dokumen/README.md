# Tugas Besar Komputasi Numerik — Topik 3 (Kelompok 4)
## Pelurusan Perspektif Dokumen Miring (*Perspective Rectification* / CamScanner)
**Eliminasi Gauss (partial pivoting) & Dekomposisi LU untuk SPL homografi 8×8**

| Anggota | NIM |
|---|---|
| Diaz Putri | 241524006 |
| Muhammad Nabil Syauqi Rasyiq | 241524018 |
| Zaidan Arkan | 241524030 |
| Mario | 241524013 |

## Isi folder

| Path | Isi |
|---|---|
| `rektifikasi/` | paket Python (semua algoritma inti dari dasar): `linsolve.py` (Gauss, LU, substitusi, invers, κ), `homography.py` (susun A·h=b, normalisasi Hartley), `warp.py` (pemetaan balik, nearest/bilinear), `corners.py` (deteksi sudut: jarak warna latar, komponen terhubung), `metrics.py`, `exact.py` (pembanding aritmetika pecahan), `synth.py` (pembangkit data uji), `cli.py` |
| `scripts/luruskan.py` | CLI: luruskan satu foto |
| `scripts/jalankan_eksperimen.py` | menjalankan ulang eksperimen E1–E9 → `hasil/hasil.json`, `hasil/gambar/*.png` |
| `tests/` | 33 uji unit (`python -m pytest tests`) |
| `data/` | 3 foto uji sintetis (`foto_*.jpg`), dokumen asli (`dokumen_asli_*.png`), homografi sebenarnya (`H_gt_*.npy`) |
| `hasil/` | angka & grafik seluruh eksperimen, contoh keluaran CLI |
| `laporan/` | pembangun laporan `.docx` (Bab 1–5, lampiran) → `Laporan_Kelompok4_Pelurusan_Dokumen.docx` (buka di Word, jawab *Yes* saat diminta memperbarui field; ekspor PDF dari Word) |

## Cara pakai

```bash
# luruskan foto (sudut otomatis; kunci rasio A4)
python scripts/luruskan.py data/foto_a4_tilt35.jpg -o hasil/demo_a4.png --paper a4

# sudut manual (urutan: kiri-atas, kanan-atas, kanan-bawah, kiri-bawah; koordinat piksel x,y)
python scripts/luruskan.py foto.jpg -o hasil.png --corners "802,450 2127,461 2015,1839 1055,1749"

# pilihan: --method lu|gauss   --normalize   --interp bilinear|nearest   --size 1240x1754

python -m pytest tests                         # uji unit
python scripts/jalankan_eksperimen.py          # semua eksperimen (±3 menit); atau: ... E2 E4
python laporan/bangun_laporan.py               # bangun ulang laporan .docx
```

Kebutuhan: Python 3.10+, `numpy`, `matplotlib`, `opencv-python` (hanya baca/tulis citra dan membuat foto uji), `Pillow` (menggambar dokumen uji), `pytest`, `python-docx` (laporan).

## Kepatuhan aturan tugas
Penyusunan SPL, Eliminasi Gauss, Dekomposisi LU, substitusi, invers/κ, normalisasi, pemetaan balik, interpolasi, Otsu, komponen terhubung, dan metrik ditulis sendiri.
`numpy.linalg.solve` dan `cv2.getPerspectiveTransform` **hanya** dipakai sebagai pembanding validasi di `tests/` dan `scripts/jalankan_eksperimen.py`.

## Temuan utama (angka lengkap di laporan)
* Gauss dan LU identik (selisih ≤ 4·10⁻¹⁶), H cocok dengan homografi sebenarnya hingga ketelitian mesin.
* **Gauss naif gagal total** pada SPL homografi dengan penataan baris baku (pivot nol pada langkah 1 atau 2); *pivoting* wajib. Pada penataan yang memungkinkan naif berjalan, galatnya ∝ 1/ε saat pivot mengecil (10⁻¹² → 5·10⁻⁵ di float64; orde 1 di float32), sedangkan *pivoting* tetap ≈ ε_mesin.
* Sumber galat dominan adalah **ketelitian sudut**, bukan aritmetika SPL: galat sudut diteruskan ≈ 1:1 ke seluruh dokumen.
* κ(A) ≈ 6·10⁶ pesimistik; normalisasi Hartley menurunkannya ke ≈ 13 tetapi tidak memperbaiki akurasi yang terukur pada float64.
* LU menghemat ≈ 2,7× (n=8) hingga 16,7× (n=64) untuk invers; untuk satu SPL per foto setara dengan Gauss, dan waktu SPL ≪ waktu warping.

## Catatan keterbatasan
Evaluasi kuantitatif memakai data sintetis (kebenaran dasar diketahui). Kartu pada data uji adalah **kartu fiktif**. Deteksi sudut otomatis sederhana (latar relatif seragam) dan gagal pada kemiringan ekstrem; gunakan `--corners` untuk kasus itu.
