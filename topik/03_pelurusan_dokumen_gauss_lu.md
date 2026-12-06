# Spesifikasi Tugas Besar: Topik 03
## Pelurusan Dokumen Miring (Perspective Rectification / CamScanner) Menggunakan Eliminasi Gauss & Dekomposisi LU

---

## 📌 Identitas Topik
- **Materi Silabus**: Sistem Persamaan Linier / SPL (Eliminasi Gauss dengan Partial Pivoting & Dekomposisi LU)
- **Bidang Aplikasi**: Computer Vision / Pengolahan Dokumen Digital
- **Tingkat Kesulitan**: Sedang
- **Target Luaran**: Aplikasi pelurus dokumen miring *from scratch*, visualisasi transformasi citra, modul solver SPL matriks $8 \times 8$, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Ketika memotret dokumen atau kartu identitas dari samping, sudut pandang kamera menyebabkan distorsi perspektif. Transformasi proyektif (Homografi 2D) memetakan titik koordinat citra miring $(x, y)$ ke titik bidang datar sempurna $(u, v)$ melalui matriks $3 \times 3$:

$$\begin{bmatrix} x' \\ y' \\ w' \end{bmatrix} = \begin{bmatrix} h_{11} & h_{12} & h_{13} \\ h_{21} & h_{22} & h_{23} \\ h_{31} & h_{32} & 1 \end{bmatrix} \begin{bmatrix} u \\ v \\ 1 \end{bmatrix}, \quad x = \frac{x'}{w'}, \quad y = \frac{y'}{w'}$$

Persamaan non-linier rasional ini dapat diubah menjadi persamaan linier untuk setiap titik:
$$h_{11} u + h_{12} v + h_{13} - h_{31} u x - h_{32} v x = x$$
$$h_{21} u + h_{22} v + h_{23} - h_{31} u y - h_{32} v y = y$$

Dengan memilih 4 titik sudut dokumen $(u_i, v_i) \to (x_i, y_i)$ untuk $i = 1, 2, 3, 4$, terbentuk **Sistem Persamaan Linier $8 \times 8$**:

$$A_{8 \times 8} \cdot \mathbf{h}_{8 \times 1} = \mathbf{b}_{8 \times 1}$$

di mana vektor solusi yang dicari adalah $\mathbf{h} = [h_{11}, h_{12}, h_{13}, h_{21}, h_{22}, h_{23}, h_{31}, h_{32}]^T$.

Mahasiswa mengimplementasikan dua metode penyelesaian SPL:
1. **Eliminasi Gauss dengan Partial Pivoting**: Memastikan elemen pivot selalu bernilai mutlak terbesar untuk mencegah kesalahan pembagian angka kecil dan menjaga kestabilan numerik.
2. **Dekomposisi LU ($A = LU$)**: Memfaktorkan matriks $A$ menjadi matriks segitiga bawah $L$ dan segitiga atas $U$, lalu menyelesaikan sistem dengan substitusi maju dan substitusi balik.

Setelah nilai 8 parameter homografi diperoleh, setiap piksel citra target diisi intensitasnya menggunakan pemetaan balik koordinat (*inverse warping*).

---

## ❓ Rumusan Masalah
1. Bagaimana cara menyusun matriks koefisien $A_{8 \times 8}$ dan vektor konstanta $\mathbf{b}_{8 \times 1}$ dari 4 pasang titik koordinat sudut dokumen untuk menentukan parameter homografi?
2. Bagaimana cara mengimplementasikan metode Eliminasi Gauss (dengan *partial pivoting*) dan Dekomposisi LU untuk menyelesaikan SPL parameter transformasi perspektif tersebut?
3. Bagaimana perbandingan akurasi numerik dan stabilitas komputasi antara Eliminasi Gauss naif tanpa pivoting versus dengan partial pivoting saat menghadapi elemen pivot mendekati nol?

---

## 🎯 Tujuan Proyek
1. Mengembangkan solver SPL Eliminasi Gauss (dengan partial pivoting) dan Dekomposisi LU murni tanpa `numpy.linalg.solve`.
2. Menerapkan solusi parameter linier untuk melakukan transformasi balik koordinat citra dokumen yang miring (*perspective warping*).
3. Menghasilkan sistem pelurus dokumen otomatis (mirip aplikasi CamScanner) dengan dokumen akhir yang simetris dan mudah dibaca.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Foto buku, nota belanja, atau kartu tanda penduduk yang dipotret dari sudut miring ($30^\circ - 45^\circ$).
2. **Eksperimen**:
   - Tunjukkan hasil matriks $L$ dan $U$ dari dekomposisi matriks $8 \times 8$.
   - Bandingkan vektor solusi $\mathbf{h}$ antara metode Gauss dan Dekomposisi LU (evaluasi norma galat $\|A\mathbf{h} - \mathbf{b}\|_2$).
   - Uji apa yang terjadi jika pivoting dinonaktifkan pada kondisi koordinat ekstrem.
   - Tampilkan foto dokumen sebelum pelurusan vs sesudah pelurusan tegak lurus.

---

## 💡 Rekomendasi Judul Laporan
> **"Implementasi Penyelesaian Sistem Persamaan Linier Menggunakan Eliminasi Gauss dan Dekomposisi LU untuk Rektifikasi Perspektif Citra Dokumen"**
