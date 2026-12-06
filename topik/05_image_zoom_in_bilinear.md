# Spesifikasi Tugas Besar: Topik 05
## Pembesaran Citra (Image Zoom-in) Menggunakan Interpolasi Spasial Bilinear vs Nearest Neighbor

---

## 📌 Identitas Topik
- **Materi Silabus**: Interpolasi & Ekstrapolasi (Interpolasi Linear, Interpolasi Bilinear 2D)
- **Bidang Aplikasi**: Computer Vision / Pengolahan Citra Digital
- **Tingkat Kesulitan**: Mudah
- **Target Luaran**: Script pembesar citra *from scratch*, visualisasi perbandingan ketajaman citra hasil zoom, evaluasi metrik MSE/PSNR, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Ketika citra diperbesar (*digital zoom-in*) sebesar faktor $S$, resolusi citra meningkat dari $M \times N$ menjadi $(S \cdot M) \times (S \cdot N)$.
Jika kita memetakan piksel lama ke piksel baru secara maju (*forward mapping*), akan muncul lubang-lubang hitam (*holes*) pada citra hasil karena tidak semua koordinat integer terpetakan.

Solusinya adalah **Inverse Coordinate Mapping**: untuk setiap koordinat integer piksel target $(x', y')$, kita cari koordinat kontinunya pada citra asal:

$$x = \frac{x' + 0.5}{S} - 0.5, \quad y = \frac{y' + 0.5}{S} - 0.5$$

Koordinat $(x, y)$ berada di antara 4 piksel tetangga terdekat:
- $x_1 = \lfloor x \rfloor, \quad x_2 = x_1 + 1$
- $y_1 = \lfloor y \rfloor, \quad y_2 = y_1 + 1$
- $\Delta x = x - x_1, \quad \Delta y = y - y_1 \quad (\in [0, 1))$

Mahasiswa mengimplementasikan dan membandingkan:
1. **Nearest Neighbor**: Mengambil nilai piksel dengan jarak terdekat (fungsi konstan piecewise):
   $$I(x', y') = I(\text{round}(x), \text{round}(y))$$
   Hasilnya cepat tetapi memunculkan efek kotak-kotak (*pixelation / jagged edges*).
2. **Interpolasi Bilinear**: Melakukan dua kali interpolasi linier searah sumbu $x$, dilanjutkan dengan interpolasi linier searah sumbu $y$:
   $$I(x, y_1) = (1 - \Delta x) I(x_1, y_1) + \Delta x I(x_2, y_1)$$
   $$I(x, y_2) = (1 - \Delta x) I(x_1, y_2) + \Delta x I(x_2, y_2)$$
   $$I(x, y) = (1 - \Delta y) I(x, y_1) + \Delta y I(x, y_2)$$
   Orde galat adalah $O(h^2)$, menghasilkan gradasi intensitas yang halus tanpa tangga piksel.

---

## ❓ Rumusan Masalah
1. Bagaimana memformulasikan algoritma interpolasi spasial Bilinear dan Nearest Neighbor pada kisi koordinat piksel diskrit 2D?
2. Mengapa metode pemetaan balik (*inverse coordinate mapping*) wajib digunakan dibandingkan pemetaan maju (*forward mapping*) dalam interpolasi citra?
3. Bagaimana perbandingan kualitas hasil pembesaran citra secara visual (efek *pixelated / jagged edges*) dan kuantitatif (metrik MSE dan PSNR)?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan algoritma interpolasi Nearest Neighbor dan Bilinear secara mandiri tanpa fungsi `cv2.resize`.
2. Menganalisis pengaruh faktor perbesaran citra ($2\times, 4\times, 8\times$) terhadap penurunan ketajaman detail citra.
3. Membandingkan waktu komputasi kedua metode dan mengukur nilai PSNR hasil rekonstruksi citra.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Citra bertekstur tajam (garis diagonal, teks/huruf kecil, dan logo).
2. **Prosedur Pengujian Ground Truth**:
   - Ambil citra asli $I_0$ ($512 \times 512$).
   - Perkecil menjadi $128 \times 128$ (downsampling $4\times$).
   - Perbesar kembali menjadi $512 \times 512$ dengan kedua metode interpolasi.
   - Hitung MSE dan PSNR terhadap citra asli $I_0$.
3. **Eksperimen**:
   - Perbandingan tabel PSNR (dB) dan waktu eksekusi pada faktor perbesaran $2\times, 4\times, 8\times$.
   - Tampilkan potongan visual zoom daerah garis diagonal untuk memperlihatkan perbedaan kehalusan.

---

## 💡 Rekomendasi Judul Laporan
> **"Analisis Komparasi Kualitas Citra Digital pada Pembesaran Spasial Menggunakan Metode Interpolasi Bilinear dan Nearest Neighbor"**
