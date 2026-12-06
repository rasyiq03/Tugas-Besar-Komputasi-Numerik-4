# Spesifikasi Tugas Besar: Topik 01
## Koreksi Distorsi Lensa Kamera (Fisheye Undistortion) dengan Newton-Raphson & Bisection

---

## 📌 Identitas Topik
- **Materi Silabus**: Solusi Persamaan Non-Linier (Akar Persamaan: Newton-Raphson & Bisection)
- **Bidang Aplikasi**: Computer Vision / Pengolahan Citra Digital
- **Tingkat Kesulitan**: Sedang
- **Target Luaran**: Script pelurus citra cembung *from scratch*, visualisasi perbandingan sebelum vs sesudah, kurva konvergensi iterasi, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Lensa kamera sudut lebar (*wide-angle / fisheye*) mengalami distorsi cembung (*barrel distortion*) yang membelokkan garis lurus menjadi melengkung.
Model matematis distorsi radial poligon Brown-Conrady menghubungkan radius piksel terdistorsi $r_d$ dengan radius citra lurus sejati $r_u$:

$$r_d = r_u (1 + k_1 r_u^2 + k_2 r_u^4)$$

di mana $k_1$ dan $k_2$ adalah koefisien distorsi radial lensa (misal $k_1 = 0.2, k_2 = 0.05$).

Untuk melakukan koreksi citra (*undistortion*), kita harus mencari posisi piksel asal $r_u$ dari setiap koordinat piksel tujuan $r_d$. Ini menghasilkan **persamaan non-linier derajat 5**:

$$f(r_u) = k_2 r_u^5 + k_1 r_u^3 + r_u - r_d = 0$$

Persamaan ini tidak memiliki solusi aljabar sederhana dan wajib diselesaikan dengan metode numerik:
1. **Metode Newton-Raphson**:
   $$f'(r_u) = 5 k_2 r_u^4 + 3 k_1 r_u^2 + 1$$
   $$r_u^{(n+1)} = r_u^{(n)} - \frac{f(r_u^{(n)})}{f'(r_u^{(n)})}$$
   Dengan tebakan awal $r_u^{(0)} = r_d$. Karena $f'(r_u) \ge 1 > 0$, metode ini dijamin tidak akan mengalami pembagian dengan nol dan konvergen kuadratik hanya dalam 3–5 iterasi.
2. **Metode Bisection**:
   Mencari akar pada interval bracketing $[0, r_d]$ dengan membagi dua interval secara berulang hingga toleransi galat $|b - a| < 10^{-5}$ tercapai.

---

## ❓ Rumusan Masalah
1. Bagaimana cara memodelkan hubungan distorsi radial lensa kamera $r_d = r_u(1 + k_1 r_u^2 + k_2 r_u^4)$ menjadi persamaan pencarian akar $f(r_u) = 0$?
2. Bagaimana perbandingan kecepatan konvergensi, jumlah iterasi, dan waktu komputasi antara metode Newton-Raphson dan Bisection dalam mencari nilai radius asli $r_u$ untuk setiap piksel citra?
3. Bagaimana kualitas visual pelurusan garis lengkung pada citra terdistorsi setelah dilakukan proses *undistortion*?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan algoritma pencarian akar non-linier Newton-Raphson dan Bisection secara mandiri (*from scratch*).
2. Membandingkan performa kedua metode numerik berdasarkan jumlah iterasi rata-rata per piksel dan waktu pemrosesan total.
3. Menghasilkan citra hasil koreksi distorsi lensa yang lurus dan bebas efek cembung (*barrel distortion*).

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Citra dengan garis-garis kisi lurus (papan catur / gedung berkisi jendela) yang dipotret dengan lensa cembung (atau dibuat cembung sintetis).
2. **Eksperimen**:
   - Bandingkan waktu eksekusi total untuk memproses citra $512 \times 512$ piksel antara metode Newton-Raphson vs Bisection.
   - Plot kurva galat $|f(r_u)|$ terhadap nomor iterasi untuk sampel 10 titik acak.
   - Tunjukkan hasil visual garis kisi sebelum dikoreksi (melengkung) vs sesudah dikoreksi (lurus).

---

## 💡 Rekomendasi Judul Laporan
> **"Penerapan Metode Newton-Raphson dan Bisection pada Koreksi Distorsi Radial Lensa Kamera Berbasis Model Polinomial"**
