# Spesifikasi Tugas Besar: Topik 09
## Deteksi Tepi Citra (Edge Detection) Menggunakan Operator Turunan Numerik Sobel, Prewitt, dan Roberts

---

## 📌 Identitas Topik
- **Materi Silabus**: Turunan Numerik (Beda Terpusat, Beda Maju, Konvolusi Diskrit 2D)
- **Bidang Aplikasi**: Computer Vision / Pengolahan Citra Digital
- **Tingkat Kesulitan**: Mudah
- **Target Luaran**: Script ekstraksi kontur tepi citra *from scratch*, visualisasi peta gradien horizontal/vertikal, analisis ketahanan terhadap noise, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Tepi (*edge*) pada citra digital didefinisikan sebagai batas perubahan intensitas piksel yang mendadak.
Secara kalkulus kontinu, laju perubahan intensitas fungsi 2D $I(x, y)$ dinyatakan oleh vektor gradien:

$$\nabla I = \begin{bmatrix} \frac{\partial I}{\partial x} \\ \frac{\partial I}{\partial y} \end{bmatrix}, \quad M(x, y) = \sqrt{\left(\frac{\partial I}{\partial x}\right)^2 + \left(\frac{\partial I}{\partial y}\right)^2}$$

Karena citra merupakan data diskrit dengan interval piksel $h = 1$, turunan parsial dihitung menggunakan skema **Turunan Numerik**:
1. **Operator Roberts (Beda Maju Diagonal Orde-1, $O(h)$)**:
   $$\frac{\partial I}{\partial x} \approx I(x+1, y+1) - I(x, y), \quad \frac{\partial I}{\partial y} \approx I(x, y+1) - I(x+1, y)$$
   Kernel: $G_x = \begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}, \quad G_y = \begin{bmatrix} 0 & 1 \\ -1 & 0 \end{bmatrix}$
2. **Operator Prewitt (Beda Terpusat Orde-2, $O(h^2)$)**:
   Menggunakan rata-rata selisih terpusat $\frac{I(x+1) - I(x-1)}{2}$ pada 3 baris:
   $$G_x = \begin{bmatrix} -1 & 0 & 1 \\ -1 & 0 & 1 \\ -1 & 0 & 1 \end{bmatrix}, \quad G_y = \begin{bmatrix} -1 & -1 & -1 \\ 0 & 0 & 0 \\ 1 & 1 & 1 \end{bmatrix}$$
3. **Operator Sobel (Beda Terpusat Terbobot Gaussian, $O(h^2)$)**:
   Memberikan bobot 2 pada baris pusat untuk meredam amplifikasi derau frekuensi tinggi:
   $$G_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix}, \quad G_y = \begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix}$$

Setelah magnitudo gradien $M(x, y)$ dihitung untuk seluruh piksel, dilakukan binerisasi ambang batas (*thresholding*) untuk menghasilkan peta tepi garis tegas:
$$\text{Edge}(x, y) = \begin{cases} 255, & M(x, y) \ge T \\ 0, & M(x, y) < T \end{cases}$$

---

## ❓ Rumusan Masalah
1. Bagaimana cara menurunkan operator gradien citra horisontal dan vertikal menggunakan skema turunan numerik beda terpusat (*central difference*) dan beda maju (*forward difference*)?
2. Bagaimana perbandingan ketajaman kontur tepi dan kontinuitas garis yang dihasilkan oleh operator Sobel, Prewitt, dan Roberts?
3. Mengapa operator Sobel lebih tahan terhadap gangguan derau (*noise*) dibandingkan operator Prewitt dan Roberts secara matematis?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan operasi konvolusi 2D dan ketiga operator turunan numerik (Sobel, Prewitt, Roberts) secara mandiri (*from scratch*).
2. Membandingkan performa ketiga operator pada berbagai jenis citra uji (citra sintetis, foto alami, dan citra terdistorsi derau Gaussian).
3. Menganalisis pengaruh pemilihan nilai ambang batas (*thresholding*) terhadap ketebalan garis tepi yang terdeteksi.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Citra geometris sederhana, foto wajah atau objek alam, dan citra yang sengaja ditambahi noise Gaussian.
2. **Eksperimen**:
   - Tampilkan visualisasi komponen gradien horizontal ($G_x$), vertikal ($G_y$), dan magnitudo total ($M$).
   - Bandingkan performa ketiga operator saat citra bersih vs citra terkena noise.
   - Variasikan nilai threshold $T \in [20, 150]$ untuk melihat pengaruhnya terhadap ketajaman tepi.

---

## 💡 Rekomendasi Judul Laporan
> **"Studi Komparasi Operator Turunan Numerik Sobel, Prewitt, dan Roberts untuk Segmentasi Garis Tepi Citra Digital"**
