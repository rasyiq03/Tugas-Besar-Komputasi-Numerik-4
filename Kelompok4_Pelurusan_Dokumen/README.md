# Tugas Besar Komputasi Numerik — Topik 3 (Kelompok 4)
## Pelurusan Perspektif Dokumen Miring (*Perspective Rectification* / CamScanner)
**Eliminasi Gauss (partial pivoting) & Dekomposisi LU untuk SPL homografi 8×8**

| Anggota | NIM |
|---|---|
| Diaz Putri Izzatunnisa | 241524008 |
| Muhammad Nabil Syauqi Rasyiq | 241524018 |
| Zaidan Arkaan Azharuddya Asshauqi | 241524030 |
| Mario Julius Christianto | 241524014 |

## Isi folder

| Path | Isi |
|---|---|
| `web/` | **halaman web untuk demo & pengujian**: `server.py` (server lokal yang memanggil paket `rektifikasi`) dan `index.html` (tampilan saja; semua hitungan di Python) |
| `docs/PENJELASAN_ALGORITMA.md` | **Dari rumus matematika ke algoritma dan kode**: homografi → SPL 8×8, Gauss, LU, Hartley, inverse warping, bilinear, κ(A), lengkap dengan contoh angka |
| `requirements.txt` | dependensi Python untuk paket, skrip, dan unit test |
| `rektifikasi/` | paket Python (semua algoritma inti dari dasar): `linsolve.py` (Gauss, LU, forward/back substitution, invers, κ), `homography.py` (susun A·h=b, normalisasi Hartley), `warp.py` (inverse warping, nearest/bilinear), `corners.py` (deteksi sudut: jarak warna latar, connected components), `metrics.py`, `exact.py` (pembanding aritmetika pecahan), `synth.py` (pembangkit data uji), `cli.py` |
| `scripts/luruskan.py` | CLI: luruskan satu foto |
| `scripts/jalankan_eksperimen.py` | menjalankan ulang eksperimen sintetis E1–E9 → `hasil/hasil.json`, `hasil/gambar/*.png` |
| `scripts/uji_data_nyata.py` | **Pengujian 2**: 14 foto asli (8 sampul, 6 halaman 382) → `hasil/nyata/*_lurus.jpg`, gambar perbandingan, `hasil/hasil_data_nyata.json`, `hasil/lembar_penilaian_tim.csv` |
| `presentasi/` *(tidak di-commit, ada di `.gitignore`)* | `Presentasi_Kelompok4.pptx` (17 salindia), `Naskah_Video_Kelompok4.docx` (dibangun dari catatan pembicara oleh `bangun_naskah.py`), `perbarui_presentasi.py` |
| `tests/` | 40 unit test (`python -m pytest tests`), termasuk uji lapisan web (`test_server.py`) |
| `data/` | data sintetis (`foto_a4/struk/kartu_*`) dengan dokumen asli dan homografi ground truth; foto asli buku (`foto_sampul_*`, `foto_halaman382_*`) |
| `hasil/` | angka & grafik eksperimen sintetis, hasil dan gambar uji foto nyata, contoh keluaran CLI |
| `laporan/` *(tidak di-commit, ada di `.gitignore`)* | pembangun laporan `.docx` (Bab 1–5, lampiran) → `Laporan_Kelompok4_Pelurusan_Dokumen.docx` (buka di Word, jawab *Yes* saat diminta memperbarui field; ekspor PDF dari Word) |

## Cara pakai

### Halaman web (disarankan untuk demo)
Halaman web **hanya menampilkan**. Seluruh perhitungan (SPL 8×8, Eliminasi Gauss, Dekomposisi LU, Hartley, inverse warping, deteksi sudut, PSNR, uji)
dikerjakan oleh program Python (paket `rektifikasi`) lewat server lokal; browser cuma mengirim pilihan pengguna dan menggambar hasilnya.
```bash
python web/server.py              # membuka http://127.0.0.1:8000 (opsi: --port 9000  --no-browser)
```
Server hanya mendengarkan `127.0.0.1` dan memakai pustaka yang sama dengan paket (numpy, opencv); tidak ada dependensi tambahan.
Membuka `index.html` langsung dari berkas (tanpa server) tidak berfungsi, dan halaman akan memberi tahu cara menjalankannya.

Alur demo: pilih foto contoh (atau unggah/seret foto sendiri) → seret keempat titik sudut pada foto, atau pakai mode *Ground truth / Tersimpan* dan *Otomatis*
→ pilih LU atau Gauss (coba juga *naif* untuk melihat kegagalan tanpa pivoting) → hasil tampil langsung. Saat titik diseret, server mengirim pratinjau beresolusi kecil
agar tetap lancar; hasil penuh dihitung begitu titik dilepas.
Tab *Rincian SPL* menampilkan matriks A, setiap tahap eliminasi (dapat digeser; jejaknya dari `gauss_eliminate(..., trace=[])`), L, U, solusi, residual, dan κ(A);
tab *Rumus ke algoritma* memuat penurunan rumus dan contoh 3×3 yang dihitung `linsolve.py`; tab *Pengujian* menjalankan self-test, seluruh unit test (`pytest`),
tiga skenario sintetis, perbandingan keempat metode, dan 14 foto asli.

### Baris perintah
```bash
# luruskan foto (sudut otomatis; kunci rasio A4)
python scripts/luruskan.py data/foto_a4_tilt35.jpg -o hasil/demo_a4.png --paper a4

# sudut manual (urutan: kiri-atas, kanan-atas, kanan-bawah, kiri-bawah; koordinat piksel x,y)
python scripts/luruskan.py foto.jpg -o hasil.png --corners "802,450 2127,461 2015,1839 1055,1749"

# pilihan: --method lu|gauss   --normalize   --interp bilinear|nearest   --size 1240x1754

python -m pytest tests                         # unit test
python scripts/jalankan_eksperimen.py          # semua eksperimen (±3 menit); atau: ... E2 E4
python scripts/uji_data_nyata.py               # Pengujian 2: 14 foto asli (sudut manual; ±40 dtk); atau: ... sampul_5
python presentasi/perbarui_presentasi.py       # tambah salindia Pengujian 2 (sekali saja)
python presentasi/bangun_naskah.py             # bangun ulang naskah video dari catatan pembicara
python laporan/bangun_laporan.py               # bangun ulang laporan .docx
```

Kebutuhan: Python 3.10+, `numpy`, `matplotlib`, `opencv-python` (hanya baca/tulis citra dan membuat foto uji), `Pillow` (menggambar dokumen uji), `pytest`, `python-docx` (laporan).

## Kepatuhan aturan tugas
Penyusunan SPL, Eliminasi Gauss, Dekomposisi LU, forward/back substitution, invers/κ, normalisasi, inverse warping, interpolasi, Otsu, connected components, dan metrik ditulis sendiri.
`numpy.linalg.solve` dan `cv2.getPerspectiveTransform` **hanya** dipakai sebagai pembanding validasi di `tests/` dan `scripts/jalankan_eksperimen.py`.

## Temuan utama (angka lengkap di laporan)
* Gauss dan LU identik (selisih ≤ 4·10⁻¹⁶), H cocok dengan homografi sebenarnya hingga ketelitian mesin.
* **Gauss naif gagal total** pada SPL homografi dengan penataan baris baku (pivot nol pada langkah 1 atau 2); *pivoting* wajib. Pada penataan yang memungkinkan naif berjalan, galatnya ∝ 1/ε saat pivot mengecil (10⁻¹² → 5·10⁻⁵ di float64; orde 1 di float32), sedangkan *pivoting* tetap ≈ ε_mesin.
* Sumber galat dominan adalah **ketelitian sudut**, bukan aritmetika SPL: galat sudut diteruskan ≈ 1:1 ke seluruh dokumen.
* κ(A) ≈ 6·10⁶ pesimistik; normalisasi Hartley menurunkannya ke ≈ 13 tetapi tidak memperbaiki akurasi yang terukur pada float64.
* LU menghemat ≈ 2,7× (n=8) hingga 16,7× (n=64) untuk invers; untuk satu SPL per foto setara dengan Gauss, dan waktu SPL ≪ waktu warping.

## Dua pengujian
1. **Pengujian 1 — data sintetis (kuantitatif).** Tiga dokumen diproyeksikan dengan kamera sintetis sehingga homografi dan dokumen asli diketahui → PSNR, galat solusi, galat sudut (E1–E9).
2. **Pengujian 2 — foto asli (dinilai tim).** 14 foto buku nyata tanpa scan datar. Deteksi sudut otomatis gagal pada 14/14 foto (latar bertekstur), jadi sudut ditandai manual. Tidak ada PSNR/MSE. Yang dilaporkan: residual SPL (≤ 1,2×10⁻¹⁵), κ(A) 2–5×10⁶ → 13–19 dengan Hartley, kesesuaian H dengan OpenCV (≤ 2×10⁻¹⁴), amplifikasi galat sudut 1,05–1,33×, plus **penilaian visual tim**: isi `hasil/lembar_penilaian_tim.csv` (rubrik K1–K4, skala 1–5) lalu salin rerata ke tabel lembar penilaian (Subbab 4.2.3) laporan.

## Catatan keterbatasan
Akurasi terukur hanya pada data sintetis (Pengujian 1). Pada foto asli (Pengujian 2) tidak ada ground truth: rasio lebar/tinggi hasil adalah asumsi (sampul 0,68; halaman 0,60–0,62), sudut ditandai manual dengan ketelitian beberapa piksel, dan kertas melengkung tidak dimodelkan. Kartu pada data sintetis adalah **kartu fiktif**. Deteksi sudut otomatis sederhana (latar relatif seragam); gunakan `--corners` untuk kasus yang gagal.
