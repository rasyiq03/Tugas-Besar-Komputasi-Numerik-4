# 01. 12 Topik Tugas Besar Komputasi Numerik Terapan
*(Disesuaikan Khusus dengan Silabus Inti Mahasiswa Vokasi)*

---

## 📌 Latar Belakang Pemilihan Topik

Seluruh topik di bawah ini disusun **100% selaras dengan 7 materi pokok perkuliahan Komputasi Numerik**:
1. **Solusi Persamaan Non-Linier** (Bisection, Regula Falsi, Newton-Raphson, Secant)
2. **Solusi Persamaan Linier / SPL** (Eliminasi Gauss, Gauss-Jordan, Dekomposisi LU)
3. **Interpolasi & Ekstrapolasi** (Linear, Bilinear, Polinomial Lagrange, Newton Divided Difference)
4. **Regresi & Fitting Kurva** (Linear Regression, Polynomial Regression Least Squares)
5. **Turunan Numerik** (Beda Maju, Beda Mundur, Beda Terpusat)
6. **Integrasi Numerik** (Kaidah Trapezoida, Simpson 1/3, Simpson 3/8)
7. **Persamaan Diferensial Biasa / PDB** (Metode Euler, Heun, Runge-Kutta Orde 4)

Topik-topik ini dirancang agar mahasiswa tidak terjebak pada teori matematika tingkat lanjut (seperti dekomposisi SVD, matriks kovariansi kompleks, atau backprop AI rumit), melainkan fokus menerapkan algoritma numerik dasar ke dalam kasus nyata **Computer Vision (CV)**, **Machine Learning (ML)**, dan **Simulasi Terapan** yang hasilnya visual, terukur, dan menarik.

---

## 📊 Tabel Rekapitulasi 12 Topik Tugas Besar

| No | Topik Proyek | Bab Silabus Terkait | Bidang Aplikasi | Tingkat Kesulitan |
|:--:|:-------------|:--------------------|:----------------|:-----------------:|
| **1** | **Koreksi Distorsi Lensa Kamera (*Fisheye / Barrel Undistortion*)** | Persamaan Non-Linier (Newton-Raphson & Bisection) | Computer Vision | Sedang |
| **2** | **Penentuan Nilai Ambang Citra Otomatis (*Bimodal Thresholding*)** | Persamaan Non-Linier (Bisection & Secant) | Computer Vision | Mudah |
| **3** | **Pelurusan Perspektif Dokumen Miring (*Perspective Rectification / CamScanner*)** | Sistem Persamaan Linier (Gauss & Dekomposisi LU) | Computer Vision | Sedang |
| **4** | **Penyelarasan Warna Citra Otomatis (*Color Balancing & Transfer*)** | Sistem Persamaan Linier (Gauss-Jordan) | Computer Vision | Mudah |
| **5** | **Pembesaran Citra (*Image Zoom-in*) Menggunakan Interpolasi Spasial** | Interpolasi (Nearest Neighbor vs Bilinear) | Computer Vision | Mudah |
| **6** | **Rekonstruksi Citra Rusak / Goresan (*Image Scratch Removal*)** | Interpolasi (Polinomial Lagrange & Newton) | Computer Vision | Mudah–Sedang |
| **7** | **Deteksi Garis Marka Jalan (*Lane Detection for Autonomous Car*)** | Regresi (Linear & Polynomial Least Squares) | Machine Learning / CV | Sedang |
| **8** | **Prediksi Tren Deret Waktu & Deteksi Anomali Data Sensor** | Regresi & Ekstrapolasi Polinomial | Machine Learning / Data Science | Mudah–Sedang |
| **9** | **Deteksi Tepi Citra (*Edge Detection: Sobel, Prewitt, Roberts*)** | Turunan Numerik (Beda Terpusat & Beda Maju) | Computer Vision | Mudah |
| **10** | **Pengukuran Luas Area Objek Tak Beraturan (Daun / Danau / Luka Medis)** | Integrasi Numerik (Trapezoida & Simpson 1/3) | Computer Vision / Pengolahan Citra | Mudah–Sedang |
| **11** | **Evaluasi Metrik Klasifikasi Machine Learning (*Area Under ROC Curve / AUC*)** | Integrasi Numerik (Trapezoida & Simpson) | Machine Learning | Mudah |
| **12** | **Simulasi Lintasan Gerak Proyektil Terpengaruh Gesekan Udara** | Persamaan Diferensial Biasa (Euler, Heun, RK4) | Fisika Komputasi / Game Engine | Sedang |

---

## 🎯 Ketentuan Pelaksanaan untuk Mahasiswa

1. **Format Kelompok**: 2–3 mahasiswa per kelompok.
2. **Implementasi Mandiri (*From Scratch*)**:
   - Kode algoritma numerik (misal loop Newton-Raphson, loop Eliminasi Gauss, formula interpolasi, rumus Simpson, loop iterasi RK4) **wajib dibuat sendiri menggunakan kode logika dasar**.
   - Tidak diperkenankan hanya memanggil fungsi instan *black-box* seperti `scipy.optimize.root`, `numpy.linalg.solve`, `cv2.resize`, atau `scipy.integrate.simpson` untuk algoritma inti.
   - Pustaka seperti `numpy` hanya digunakan untuk struktur array/matriks dasar, dan `matplotlib` diizinkan penuh untuk visualisasi hasil grafik/citra.
