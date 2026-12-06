# Panduan & Dokumen Tugas Besar Komputasi Numerik 2026
**Program Studi D3/D4 Teknik Informatika / Komputer - POLBAN**

Repositori ini memuat seluruh dokumen kelengkapan pelaksanaan Tugas Besar Mata Kuliah **Komputasi Numerik**. Format telah disesuaikan khusus dengan **7 materi pokok perkuliahan vokasi**:
1. Solusi Persamaan Non-Linier (Akar: Bisection, Regula Falsi, Newton-Raphson, Secant)
2. Solusi Persamaan Linier / SPL (Eliminasi Gauss, Gauss-Jordan, Dekomposisi LU)
3. Interpolasi & Ekstrapolasi (Bilinear, Polinomial Lagrange, Newton Divided Difference)
4. Regresi & Fitting Kurva (Linear & Polynomial Regression Least Squares)
5. Turunan Numerik (Beda Maju, Beda Mundur, Beda Terpusat)
6. Integrasi Numerik (Kaidah Trapezoida & Kaidah Simpson 1/3)
7. Persamaan Diferensial Biasa / PDB (Metode Euler, Heun, Runge-Kutta Orde 4)

---

## 📁 Struktur Dokumen Utama

1. [01_Daftar_Topik_Tugas_Besar.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/01_Daftar_Topik_Tugas_Besar.md)  
   Daftar 12 topik aplikatif yang selaras dengan 7 materi silabus kuliah, mencakup bidang aplikasi, metode numerik, dan tingkat kesulitan.
2. [02_Rubrik_Penilaian_Tugas_Besar.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/02_Rubrik_Penilaian_Tugas_Besar.md)  
   Rubrik penilaian tugas besar dengan total bobot 100%, kriteria deskriptif per rentang skor, dan lembar rekapitulasi nilai (*score sheet*).
3. [03_Format_dan_Kerangka_Laporan.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/03_Format_dan_Kerangka_Laporan.md)  
   Panduan sistematika laporan dari Bab 1 hingga Bab 5, format penulisan ilmiah, dan contoh judul yang representatif.
4. [04_Kompilasi_Rumusan_Masalah_dan_Tujuan.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/04_Kompilasi_Rumusan_Masalah_dan_Tujuan.md)  
   Kompilasi lengkap rumusan masalah dan tujuan untuk ke-12 topik silabus inti dalam satu dokumen ringkas.
5. [05_Konsep_Komputasi_Numerik_Mendalam.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/05_Konsep_Komputasi_Numerik_Mendalam.md)  
   Panduan konsep teoritis untuk 7 bab silabus: penurunan rumus, analisis galat pemotongan vs pembulatan, kestabilan metode, dan algoritma.

---

## 📂 Dokumen Spesifikasi Detail Per Topik (Folder `topik/`)

Setiap topik disediakan dalam 1 file mandiri yang memuat konsep matematis, penurunan rumus numerik, rumusan masalah, tujuan, rancangan eksperimen, dan rekomendasi judul:

| No | Topik | Bab Silabus Terkait | File Dokumen |
|:--:|-------|---------------------|--------------|
| 1 | Koreksi Distorsi Lensa Kamera (*Fisheye Undistortion*) | Persamaan Non-Linier (Newton-Raphson & Bisection) | [topik/01_koreksi_distorsi_lensa_newton_raphson.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/01_koreksi_distorsi_lensa_newton_raphson.md) |
| 2 | Penentuan Nilai Ambang Citra Otomatis (*Bimodal Thresholding*) | Persamaan Non-Linier (Bisection & Secant) | [topik/02_thresholding_citra_bisection_secant.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/02_thresholding_citra_bisection_secant.md) |
| 3 | Pelurusan Dokumen Miring (*Perspective CamScanner*) | SPL (Eliminasi Gauss & Dekomposisi LU) | [topik/03_pelurusan_dokumen_gauss_lu.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/03_pelurusan_dokumen_gauss_lu.md) |
| 4 | Penyelarasan Warna Citra Otomatis (*Color Balancing*) | SPL (Eliminasi Gauss-Jordan & Inversi) | [topik/04_penyelarasan_warna_gauss_jordan.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/04_penyelarasan_warna_gauss_jordan.md) |
| 5 | Pembesaran Citra (*Image Zoom-in*) Spasial | Interpolasi (Nearest Neighbor vs Bilinear) | [topik/05_image_zoom_in_bilinear.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/05_image_zoom_in_bilinear.md) |
| 6 | Rekonstruksi Citra Rusak / Goresan (*Scratch Removal*) | Interpolasi (Polinomial Lagrange & Newton) | [topik/06_scratch_removal_lagrange_newton.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/06_scratch_removal_lagrange_newton.md) |
| 7 | Deteksi Garis Marka Jalan (*Lane Detection*) | Regresi (Linear & Polynomial Least Squares) | [topik/07_deteksi_marka_jalan_regresi.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/07_deteksi_marka_jalan_regresi.md) |
| 8 | Prediksi Tren Deret Waktu & Deteksi Anomali Data Sensor | Regresi & Ekstrapolasi Polinomial | [topik/08_prediksi_deret_waktu_ekstrapolasi.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/08_prediksi_deret_waktu_ekstrapolasi.md) |
| 9 | Deteksi Tepi Citra (*Edge Detection: Sobel, Prewitt, Roberts*) | Turunan Numerik (Beda Terpusat & Maju) | [topik/09_deteksi_tepi_sobel_prewitt_roberts.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/09_deteksi_tepi_sobel_prewitt_roberts.md) |
| 10 | Pengukuran Luas Area Objek Tak Beraturan (Daun/Danau) | Integrasi Numerik (Trapezoida & Simpson 1/3) | [topik/10_pengukuran_luas_daun_simpson_trapezoida.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/10_pengukuran_luas_daun_simpson_trapezoida.md) |
| 11 | Evaluasi Metrik Klasifikasi Machine Learning (*AUC-ROC*) | Integrasi Numerik (Trapezoida Interval Tak Seragam) | [topik/11_evaluasi_kurva_auc_roc_integrasi.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/11_evaluasi_kurva_auc_roc_integrasi.md) |
| 12 | Simulasi Lintasan Gerak Proyektil Berhambatan Udara | Persamaan Diferensial Biasa (Euler, Heun, RK4) | [topik/12_simulasi_gerak_proyektil_ode.md](file:///home/Data/polban/komputasi%20numerik%202026/tugas%20besar/topik/12_simulasi_gerak_proyektil_ode.md) |
