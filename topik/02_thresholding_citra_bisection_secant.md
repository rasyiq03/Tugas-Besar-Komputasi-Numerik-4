# Spesifikasi Tugas Besar: Topik 02
## Penentuan Nilai Ambang Citra Otomatis (Bimodal Thresholding) Menggunakan Bisection & Secant

---

## 📌 Identitas Topik
- **Materi Silabus**: Solusi Persamaan Non-Linier (Akar Persamaan: Bisection & Secant)
- **Bidang Aplikasi**: Computer Vision / Segmentasi Citra Digital
- **Tingkat Kesulitan**: Mudah
- **Target Luaran**: Script segmentasi biner otomatis, plot histogram bimodal dan titik potong akar, tabel perbandingan iterasi Bisection vs Secant, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Segmentasi citra ke dalam dua kelas (objek vs latar belakang) bergantung pada penentuan nilai ambang batas intensitas abu-abu $T \in [0, 255]$.
Pada citra dengan kontras jelas, histogram intensitas membentuk dua puncak (*bimodal distribution*) yang dapat didekati sebagai dua kurva distribusi normal Gaussian:

$$g_1(T) = A_1 \exp\left( -\frac{(T - \mu_1)^2}{2\sigma_1^2} \right) \quad \text{(Latar Belakang)}$$

$$g_2(T) = A_2 \exp\left( -\frac{(T - \mu_2)^2}{2\sigma_2^2} \right) \quad \text{(Objek Depan)}$$

Titik ambang optimal $T^*$ adalah titik persimpangan di mana probabilitas kedua kelas bernilai sama, yang ekuivalen dengan mencari akar persamaan non-linier:

$$f(T) = g_1(T) - g_2(T) = 0$$

Mahasiswa mengimplementasikan dan membandingkan dua metode:
1. **Metode Bisection**: Interval awal diapit di antara dua puncak rata-rata: $[a, b] = [\mu_1, \mu_2]$. Karena $g_1(\mu_1) > g_2(\mu_1)$ dan $g_1(\mu_2) < g_2(\mu_2)$, nilai $f(\mu_1) \cdot f(\mu_2) < 0$, sehingga akar pasti ditemukan dengan aman.
2. **Metode Secant**: Menggunakan dua tebakan awal tanpa perlu kurungan ketat, memperbarui nilai melalui kemiringan secant:
   $$T_{n+1} = T_n - f(T_n) \frac{T_n - T_{n-1}}{f(T_n) - f(T_{n-1})}$$

Setelah nilai $T^*$ diperoleh, citra dibinerkan menjadi hitam-putih:
$$\text{CitraBiner}(x, y) = \begin{cases} 255, & I(x, y) \ge T^* \\ 0, & I(x, y) < T^* \end{cases}$$

---

## ❓ Rumusan Masalah
1. Bagaimana cara memodelkan histogram citra bimodal sebagai penjumlahan dua fungsi Gaussian dan merumuskan titik potong optimalnya sebagai persamaan $f(T) = f_1(T) - f_2(T) = 0$?
2. Bagaimana perbandingan efisiensi dan kestabilan metode Bisection versus metode Secant dalam menemukan nilai ambang batas pemisah objek dan latar belakang?
3. Bagaimana pengaruh pemilihan tebakan awal (*initial guess*) terhadap keberhasilan konvergensi metode Secant?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan metode Bisection dan Secant untuk mencari nilai ambang binerisasi citra secara otomatis.
2. Menganalisis kecepatan konvergensi (jumlah iterasi dan galat aproksimasi) antara metode bracketing (Bisection) dan metode terbuka (Secant).
3. Mengevaluasi kebersihan hasil segmentasi citra hitam-putih (*binary mask*) pada berbagai kondisi kontras citra.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Minimal 3 citra dokumen teks bertinta hitam di atas kertas putih, citra koin di atas meja, atau citra sel mikroskopis.
2. **Eksperimen**:
   - Plot kurva histogram asli beserta kurva fitting Gaussian $g_1(T)$ dan $g_2(T)$.
   - Perbandingan jumlah iterasi konvergensi antara Bisection (toleransi $\epsilon = 10^{-4}$) dan Secant.
   - Analisis sensitivitas tebakan awal Secant: apa yang terjadi jika tebakan awal dipilih di luar rentang $[\mu_1, \mu_2]$.
   - Tampilkan citra biner hasil segmentasi.

---

## 💡 Rekomendasi Judul Laporan
> **"Implementasi Metode Bisection dan Secant untuk Penentuan Nilai Ambang Binerisasi Citra Bimodal Berbasis Pemrograman Python"**
