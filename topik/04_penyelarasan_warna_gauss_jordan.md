# Spesifikasi Tugas Besar: Topik 04
## Penyelarasan Warna Citra Otomatis Menggunakan Solusi SPL Gauss-Jordan

---

## 📌 Identitas Topik
- **Materi Silabus**: Sistem Persamaan Linier / SPL (Eliminasi Gauss-Jordan & Inversi Matriks)
- **Bidang Aplikasi**: Computer Vision / Penyuntingan Citra Digital
- **Tingkat Kesulitan**: Mudah
- **Target Luaran**: Script transfer gaya warna citra *from scratch*, visualisasi perbandingan sebelum/sesudah, modul inversi matriks Gauss-Jordan, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Penyelarasan palet warna (*Color Transfer / Color Grading*) bertujuan mengubah nuansa warna citra sumber (misal foto yang terlihat kusam atau kebiruan) agar mengikuti atmosfer warna citra referensi (misal foto senja yang bernuansa hangat kemerahan).

Secara matematis, transformasi warna dapat dimodelkan sebagai pemetaan affine 3D pada ruang warna RGB:

$$\begin{bmatrix} R' \\ G' \\ B' \end{bmatrix} = \begin{bmatrix} m_{11} & m_{12} & m_{13} \\ m_{21} & m_{22} & m_{23} \\ m_{31} & m_{32} & m_{33} \end{bmatrix} \begin{bmatrix} R \\ G \\ B \end{bmatrix} + \begin{bmatrix} t_1 \\ t_2 \\ t_3 \end{bmatrix}$$

Untuk menyelaraskan distribusi warna, matriks transformasi $M_{3 \times 3}$ diturunkan dari relasi kovariansi warna:
$$M \cdot \Sigma_{\text{sumber}} = \Sigma_{\text{referensi}} \implies M = \Sigma_{\text{referensi}} \cdot (\Sigma_{\text{sumber}})^{-1}$$

Mahasiswa mengimplementasikan metode **Eliminasi Gauss-Jordan** untuk:
1. Menyelesaikan sistem persamaan linier $3 \times 3$ secara simultan.
2. Menghitung invers matriks kovariansi $(\Sigma_{\text{sumber}})^{-1}$ dengan menjejerkan matriks identitas pada matriks augmentasi:
   $$[\Sigma_{\text{sumber}} \mid I_{3 \times 3}] \xrightarrow{\text{Gauss-Jordan}} [I_{3 \times 3} \mid (\Sigma_{\text{sumber}})^{-1}]$$

Setiap langkah eliminasi dilakukan secara bertahap pada baris atas dan baris bawah sampai diagonal utama menjadi 1 dan seluruh elemen lainnya nol.

---

## ❓ Rumusan Masalah
1. Bagaimana merumuskan model transformasi warna linier (*affine color transfer*) $3 \times 3$ antar-channel RGB sebagai sistem persamaan linier?
2. Bagaimana cara mengimplementasikan metode eliminasi Gauss-Jordan untuk menghitung matriks transformasi warna dan invers matriks secara simultan?
3. Bagaimana kualitas visual dan kemiripan distribusi histogram citra hasil transfer warna dibandingkan dengan citra referensi?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan algoritma Eliminasi Gauss-Jordan dari awal (*from scratch*) untuk menyelesaikan SPL transfer warna.
2. Mengubah nuansa warna foto target agar menyerupai palet warna foto acuan (misal mengubah foto siang menjadi bernuansa senja/hangat).
3. Mengevaluasi keselarasan warna secara kuantitatif melalui perbandingan rata-rata dan deviasi standar channel R, G, dan B.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Pasangan foto pemandangan siang hari (citra sumber) dan foto pemandangan sore bernuansa senja hangat (citra referensi).
2. **Eksperimen**:
   - Tampilkan langkah-langkah eliminasi matriks augmentasi Gauss-Jordan pada terminal/laporan.
   - Evaluasi galat inversi $\| \Sigma \cdot \Sigma^{-1} - I \|_F$.
   - Tampilkan plot histogram warna 3D atau histogram RGB sebelum vs sesudah penyelarasan warna.

---

## 💡 Rekomendasi Judul Laporan
> **"Penerapan Eliminasi Gauss-Jordan pada Pemodelan Transformasi Affine Warna RGB untuk Color Transfer Citra Digital"**
