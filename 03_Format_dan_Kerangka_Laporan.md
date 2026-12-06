# 03. Format dan Kerangka Laporan Tugas Besar

Dokumen ini merupakan pedoman baku sistematika penulisan laporan akhir Tugas Besar Komputasi Numerik. Seluruh kelompok diharapkan mengikuti format dan standar penulisan di bawah ini.

---

## 📐 Standar Format Penulisan

- **Ukuran Kertas**: A4 (210 x 297 mm)
- **Margin**:
  - Kiri: 4 cm
  - Kanan: 3 cm
  - Atas: 3 cm
  - Bawah: 3 cm
- **Jenis Font**: Times New Roman (ukuran 12 pt) atau Arial / Calibri (ukuran 11 pt), konsisten untuk seluruh dokumen.
- **Spasi**: 1.5 spasi (khusus abstrak dan keterangan kode dapat 1 spasi).
- **Nomor Halaman**:
  - Halaman awal (Kata Pengantar, Daftar Isi, dll): Romawi kecil (`i, ii, iii, ...`) di tengah bawah.
  - Halaman Bab Utama (Bab 1 s.d. Lampiran): Angka Arab (`1, 2, 3, ...`) di kanan atas, kecuali halaman judul bab di tengah bawah.
- **Tabel & Gambar**: Diberi nomor dan judul sesuai nomor bab (Contoh: `Gambar 3.1 Flowchart Metode`, `Tabel 4.2 Perbandingan Nilai MSE`).

---

## 📑 Struktur dan Sistematika Laporan

```
HALAMAN JUDUL (COVER)
LEMBAR PENGESAHAN (Opsional / Sesuai Format Jurusan)
KATA PENGANTAR
DAFTAR ISI
DAFTAR GAMBAR
DAFTAR TABEL

BAB 1 PENDAHULUAN
  1.1 Latar Belakang
  1.2 Rumusan Masalah
  1.3 Tujuan Penelitian / Tugas Besar
  1.4 Manfaat
  1.5 Batasan Masalah

BAB 2 TINJAUAN PUSTAKA
  2.1 Konsep Dasar Komputasi Numerik Terkait Topik
  2.2 Teori Metode Numerik yang Digunakan
  2.3 Penelitian atau Penerapan Terkait

BAB 3 METODOLOGI
  3.1 Alur Pengerjaan (Diagram Alir / Flowchart)
  3.2 Metode Numerik yang Diimplementasikan
  3.3 Dataset / Citra / Data Uji yang Digunakan
  3.4 Lingkungan Pengembangan, Tools, dan Library
  3.5 Rancangan Eksperimen dan Parameter Uji

BAB 4 HASIL DAN PEMBAHASAN
  4.1 Implementasi Kode Program
  4.2 Hasil Visualisasi dan Pengujian
  4.3 Perbandingan Metode dan Variasi Parameter
  4.4 Analisis Galat (Error Analysis) dan Kinerja Komputasi
  4.5 Pembahasan Mendalam

BAB 5 KESIMPULAN DAN SARAN
  5.1 Kesimpulan
  5.2 Saran

DAFTAR PUSTAKA
LAMPIRAN
  Lampiran A: Kode Sumber Lengkap (*Clean Code*)
  Lampiran B: Data Uji & Hasil Tangkapan Layar Tambahan
```

---

## 📖 Panduan Isi Tiap Bab

### HALAMAN JUDUL (COVER)
Memuat:
- Judul Proyek yang representatif, spesifik, dan memuat metode numerik yang digunakan.
- Logo resmi Politeknik Negeri Bandung.
- Nama lengkap dan NIM seluruh anggota kelompok.
- Program Studi, Jurusan, dan Tahun Akademik (contoh: *D3 Teknik Informatika, Jurusan Teknik Komputer dan Informatika, Politeknik Negeri Bandung, 2026*).

### BAB 1: PENDAHULUAN
- **1.1 Latar Belakang**: Menjelaskan konteks permasalahan nyata di dunia rekayasa perangkat lunak / komputasi, mengapa pendekatan analitik sulit atau tidak efisien, dan mengapa metode numerik dibutuhkan.
- **1.2 Rumusan Masalah**: 2 hingga 3 pertanyaan spesifik yang berfokus pada implementasi, perbandingan kinerja, dan analisis galat.
- **1.3 Tujuan**: Poin-poin tindakan yang menjawab rumusan masalah secara langsung.
- **1.4 Manfaat**: Manfaat akademis dan praktis bagi mahasiswa dan pengguna perangkat lunak.
- **1.5 Batasan Masalah**: Menjelaskan batasan ruang lingkup data, asumsi komputasi, dan batasan algoritma agar pengerjaan fokus dan realistis.

### BAB 2: TINJAUAN PUSTAKA
- **2.1 Konsep Dasar Komputasi Numerik**: Pemahaman diskritisasi, orde konvergensi, galat pemotongan (*truncation error*), dan pembulatan (*round-off error*).
- **2.2 Teori Metode Numerik**: Menuliskan persamaan matematis lengkap, penurunan rumus aproksimasi, dan algoritma langkah-demi-langkah.
- **2.3 Penelitian / Penerapan Terkait**: Referensi jurnal/paper atau studi kasus industri yang memanfaatkan metode tersebut.

### BAB 3: METODOLOGI
- **3.1 Alur Pengerjaan**: Diagram alir (flowchart) dari input data, pra-pemrosesan, iterasi numerik, hingga evaluasi output.
- **3.2 Metode Numerik**: Penjelasan implementasi algoritma dalam bentuk pseudo-code.
- **3.3 Dataset**: Spesifikasi citra, dataset tabular sintetis/real yang digunakan untuk evaluasi.
- **3.4 Tools**: Bahasa pemrograman (Python), versi library pembantu (`numpy`, `matplotlib`, `opencv` jika diizinkan untuk I/O).
- **3.5 Rancangan Eksperimen**: Parameter apa saja yang divariasikan (misal: step size $h$, learning rate $\alpha$, rank $k$, rasio kompresi, variansi noise $\sigma$).

### BAB 4: HASIL DAN PEMBAHASAN
- **4.1 Implementasi Kode**: Potongan kode (*code snippets*) kunci yang merepresentasikan algoritma numerik buatan sendiri (bukan library instan).
- **4.2 Visualisasi Hasil**: Tampilan visual perbandingan hasil sebelum dan sesudah komputasi.
- **4.3 Perbandingan Metode / Parameter**: Tabel atau grafik hasil variasi hyperparameter.
- **4.4 Analisis Galat**: Perhitungan metrik kuantitatif (MSE, RMSE, PSNR, L2-norm, galat absolut/relatif).
- **4.5 Pembahasan**: Menjawab mengapa suatu metode lebih unggul dari metode lain, kapan metode gagal konvergen, dan korelasi antara teori numerik dengan hasil riil.

### BAB 5: KESIMPULAN DAN SARAN
- **5.1 Kesimpulan**: Pernyataan lugas yang menjawab setiap butir tujuan penelitian berdasarkan data empiris yang diperoleh.
- **5.2 Saran**: Peluang optimasi lebih lanjut (misal: integrasi GPU, pemilihan metode aproksimasi adaptif, ekspansi ke dimensi lebih tinggi).

---

## 💡 Contoh Formulasi Judul yang Baik

> ✅ **Contoh Baik 1**:  
> *"Implementasi dan Analisis Perbandingan Operator Diferensiasi Numerik (Sobel, Prewitt, dan Roberts) untuk Deteksi Tepi Citra Digital"*

> ✅ **Contoh Baik 2**:  
> *"Optimasi Pembesaran Citra Menggunakan Metode Interpolasi Bilinear dan Bicubic Berbasis Pemrograman Python"*

> ✅ **Contoh Baik 3**:  
> *"Simulasi Dinamika Gerak Proyektil Terpengaruh Hambatan Udara Menggunakan Metode Runge-Kutta Orde 4 dan Euler"*

> ❌ **Contoh Kurang Tepat (Terlalu Umum)**:  
> *"Deteksi Tepi dengan Python"* *(tidak menyebut metode numerik dan tujuan analisis)*.
