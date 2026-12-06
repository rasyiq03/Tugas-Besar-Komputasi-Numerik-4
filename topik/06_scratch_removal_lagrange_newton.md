# Spesifikasi Tugas Besar: Topik 06
## Rekonstruksi Citra Rusak / Goresan (Image Scratch Removal) dengan Interpolasi Polinomial Lagrange & Newton

---

## 📌 Identitas Topik
- **Materi Silabus**: Interpolasi & Ekstrapolasi (Polinomial Lagrange & Newton Divided Difference)
- **Bidang Aplikasi**: Computer Vision / Restorasi Citra Digital (Inpainting 1D)
- **Tingkat Kesulitan**: Mudah – Sedang
- **Target Luaran**: Script pemulihan goresan citra *from scratch*, plot kurva interpolasi piksel, visualisasi foto sebelum dan sesudah restorasi, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Foto-foto arsip lama seringkali mengalami kerusakan fisik berupa garis goresan (*scratches*) vertikal atau horizontal di mana nilai intensitas piksel hilang (bernilai 0 atau 255 permanen).

Masalah restorasi piksel hilang ini dapat dimodelkan sebagai **masalah interpolasi 1D**:
Misalkan pada baris citra ke-$y$, terdapat goresan selebar $k$ piksel pada koordinat $x \in [x_{\text{awal}}, x_{\text{akhir}}]$.
Kita mengambil $n+1$ piksel sehat di sisi kiri dan sisi kanan goresan sebagai simpul titik acuan: $(x_0, I_0), (x_1, I_1), \dots, (x_n, I_n)$.

Mahasiswa mengimplementasikan dan membandingkan dua metode interpolasi polinomial derajat $n$:
1. **Polinomial Interpolasi Lagrange**:
   $$P_n(x) = \sum_{i=0}^n I_i \cdot L_i(x), \quad L_i(x) = \prod_{j=0, j \neq i}^n \frac{x - x_j}{x_i - x_j}$$
2. **Polinomial Beda Terbagi Newton**:
   $$P_n(x) = f[x_0] + f[x_0, x_1](x - x_0) + \dots + f[x_0, \dots, x_n] \prod_{j=0}^{n-1} (x - x_j)$$
   di mana tabel beda terbagi dihitung secara rekursif:
   $$f[x_i, \dots, x_{i+k}] = \frac{f[x_{i+1}, \dots, x_{i+k}] - f[x_i, \dots, x_{i+k-1}]}{x_{i+k} - x_i}$$

Piksel-piksel pada area goresan kemudian diisi dengan nilai hasil evaluasi $P_n(x)$ yang dibulatkan dan dikliping ke rentang $[0, 255]$.

**Analisis Fenomena Runge**: Mahasiswa mengamati apa yang terjadi jika derajat polinomial dinaikkan terlalu tinggi (misal $n > 7$). Terjadi osilasi liar pada ujung-ujung interval interpolasi yang justru merusak kualitas restorasi citra.

---

## ❓ Rumusan Masalah
1. Bagaimana cara mendeteksi piksel rusak pada garis goresan dan menyusun titik-titik tetangga yang valid sebagai simpul interpolasi?
2. Bagaimana perbandingan akurasi nilai piksel rekonstruksi yang dihasilkan oleh Polinomial Interpolasi Lagrange versus Polinomial Beda Terbagi Newton?
3. Bagaimana fenomena Runge (*Runge's phenomenon*) mempengaruhi hasil interpolasi jika derajat polinomial yang digunakan terlalu tinggi ($n > 5$)?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan algoritma Interpolasi Polinomial Lagrange dan Newton Divided Difference dari dasar.
2. Memulihkan baris piksel citra foto tua yang hilang atau tergores (*1D image inpainting*) menggunakan piksel tetangga yang sehat.
3. Menganalisis batas derajat polinomial optimal agar rekonstruksi halus tanpa terjadi osilasi liar pada tepi goresan.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Foto wajah atau pemandangan yang diberi goresan garis buatan (*synthetic scratch*) selebar 3 hingga 10 piksel, serta foto arsip asli yang tergores.
2. **Eksperimen**:
   - Plot kurva profil intensitas 1D: bandingkan kurva asli, kurva terpotong goresan, dan kurva hasil fitting polinomial.
   - Variasikan derajat polinomial $n \in \{1, 2, 3, 5, 8, 12\}$ untuk mendemonstrasikan munculnya Fenomena Runge.
   - Evaluasi metrik MSE pada area goresan sintetis terhadap citra asli sebelum dirusak.

---

## 💡 Rekomendasi Judul Laporan
> **"Restorasi Citra Digital Tergores Menggunakan Polinomial Interpolasi Lagrange dan Beda Terbagi Newton Serta Analisis Fenomena Runge"**
