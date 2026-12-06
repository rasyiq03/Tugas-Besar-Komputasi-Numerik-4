# 04. Kompilasi Rumusan Masalah dan Tujuan (12 Topik Silabus Inti)

Dokumen ini memuat rumusan masalah dan tujuan untuk ke-12 topik tugas besar komputasi numerik yang diselaraskan dengan silabus perkuliahan.

---

### Topik 1: Koreksi Distorsi Lensa Kamera (*Fisheye Undistortion*) dengan Newton-Raphson & Bisection
*Materi: Solusi Persamaan Non-Linier*

**Rumusan Masalah:**
1. Bagaimana cara memodelkan hubungan distorsi radial lensa kamera $r_d = r_u(1 + k_1 r_u^2 + k_2 r_u^4)$ menjadi persamaan pencarian akar $f(r_u) = 0$?
2. Bagaimana perbandingan kecepatan konvergensi, jumlah iterasi, dan waktu komputasi antara metode Newton-Raphson dan Bisection dalam mencari nilai radius asli $r_u$ untuk setiap piksel citra?
3. Bagaimana kualitas visual pelurusan garis lengkung pada citra terdistorsi setelah dilakukan proses *undistortion*?

**Tujuan:**
1. Mengimplementasikan algoritma pencarian akar non-linier Newton-Raphson dan Bisection secara mandiri (*from scratch*).
2. Membandingkan performa kedua metode numerik berdasarkan jumlah iterasi rata-rata per piksel dan waktu pemrosesan total.
3. Menghasilkan citra hasil koreksi distorsi lensa yang lurus dan bebas efek cembung (*barrel distortion*).

---

### Topik 2: Penentuan Nilai Ambang Citra Otomatis (*Bimodal Thresholding*) Menggunakan Bisection & Secant
*Materi: Solusi Persamaan Non-Linier*

**Rumusan Masalah:**
1. Bagaimana cara memodelkan histogram citra bimodal sebagai penjumlahan dua fungsi Gaussian dan merumuskan titik potong optimalnya sebagai persamaan $f(T) = f_1(T) - f_2(T) = 0$?
2. Bagaimana perbandingan efisiensi dan kestabilan metode Bisection versus metode Secant dalam menemukan nilai ambang batas pemisah objek dan latar belakang?
3. Bagaimana pengaruh pemilihan tebakan awal (*initial guess*) terhadap keberhasilan konvergensi metode Secant?

**Tujuan:**
1. Mengimplementasikan metode Bisection dan Secant untuk mencari nilai ambang binerisasi citra secara otomatis.
2. Menganalisis kecepatan konvergensi (jumlah iterasi dan galat aproksimasi) antara metode bracketing (Bisection) dan metode terbuka (Secant).
3. Mengevaluasi kebersihan hasil segmentasi citra hitam-putih (*binary mask*) pada berbagai kondisi kontras citra.

---

### Topik 3: Pelurusan Dokumen Miring (*Perspective Rectification*) Menggunakan Eliminasi Gauss & Dekomposisi LU
*Materi: Solusi Sistem Persamaan Linier (SPL)*

**Rumusan Masalah:**
1. Bagaimana cara menyusun matriks koefisien $A_{8 \times 8}$ dan vektor konstanta $\mathbf{b}_{8 \times 1}$ dari 4 pasang titik koordinat sudut dokumen untuk menentukan parameter homografi?
2. Bagaimana cara mengimplementasikan metode Eliminasi Gauss (dengan *partial pivoting*) dan Dekomposisi LU untuk menyelesaikan SPL parameter transformasi perspektif tersebut?
3. Bagaimana perbandingan akurasi numerik dan stabilitas komputasi antara Eliminasi Gauss naif tanpa pivoting versus dengan partial pivoting saat menghadapi elemen pivot mendekati nol?

**Tujuan:**
1. Mengembangkan solver SPL Eliminasi Gauss (dengan partial pivoting) dan Dekomposisi LU murni tanpa `numpy.linalg.solve`.
2. Menerapkan solusi parameter linier untuk melakukan transformasi balik koordinat citra dokumen yang miring (*perspective warping*).
3. Menghasilkan sistem pelurus dokumen otomatis (mirip aplikasi CamScanner) dengan dokumen akhir yang simetris dan mudah dibaca.

---

### Topik 4: Penyelarasan Warna Citra Otomatis Menggunakan Solusi SPL Gauss-Jordan
*Materi: Solusi Sistem Persamaan Linier (SPL)*

**Rumusan Masalah:**
1. Bagaimana merumuskan model transformasi warna linier (*affine color transfer*) $3 \times 3$ antar-channel RGB sebagai sistem persamaan linier?
2. Bagaimana cara mengimplementasikan metode eliminasi Gauss-Jordan untuk menghitung matriks transformasi warna dan invers matriks secara simultan?
3. Bagaimana kualitas visual dan kemiripan distribusi histogram citra hasil transfer warna dibandingkan dengan citra referensi?

**Tujuan:**
1. Mengimplementasikan algoritma Eliminasi Gauss-Jordan dari awal (*from scratch*) untuk menyelesaikan SPL transfer warna.
2. Mengubah nuansa warna foto target agar menyerupai palet warna foto acuan (misal mengubah foto siang menjadi bernuansa senja/hangat).
3. Mengevaluasi keselarasan warna secara kuantitatif melalui perbandingan rata-rata dan deviasi standar channel R, G, dan B.

---

### Topik 5: Pembesaran Citra (*Image Zoom-in*) Menggunakan Interpolasi Spasial Bilinear vs Nearest Neighbor
*Materi: Interpolasi & Ekstrapolasi*

**Rumusan Masalah:**
1. Bagaimana memformulasikan algoritma interpolasi spasial Bilinear dan Nearest Neighbor pada kisi koordinat piksel diskrit 2D?
2. Mengapa metode pemetaan balik (*inverse coordinate mapping*) wajib digunakan dibandingkan pemetaan maju (*forward mapping*) dalam interpolasi citra?
3. Bagaimana perbandingan kualitas hasil pembesaran citra secara visual (efek *pixelated / jagged edges*) dan kuantitatif (metrik MSE dan PSNR)?

**Tujuan:**
1. Mengimplementasikan algoritma interpolasi Nearest Neighbor dan Bilinear secara mandiri tanpa fungsi `cv2.resize`.
2. Menganalisis pengaruh faktor perbesaran citra ($2\times, 4\times, 8\times$) terhadap penurunan ketajaman detail citra.
3. Membandingkan waktu komputasi kedua metode dan mengukur nilai PSNR hasil rekonstruksi citra.

---

### Topik 6: Rekonstruksi Citra Rusak / Goresan (*Image Scratch Removal*) dengan Interpolasi Polinomial Lagrange & Newton
*Materi: Interpolasi & Ekstrapolasi*

**Rumusan Masalah:**
1. Bagaimana cara mendeteksi piksel rusak pada garis goresan dan menyusun titik-titik tetangga yang valid sebagai simpul interpolasi?
2. Bagaimana perbandingan akurasi nilai piksel rekonstruksi yang dihasilkan oleh Polinomial Interpolasi Lagrange versus Polinomial Beda Terbagi Newton?
3. Bagaimana fenomena Runge (*Runge's phenomenon*) mempengaruhi hasil interpolasi jika derajat polinomial yang digunakan terlalu tinggi ($n > 5$)?

**Tujuan:**
1. Mengimplementasikan algoritma Interpolasi Polinomial Lagrange dan Newton Divided Difference dari dasar.
2. Memulihkan baris piksel citra foto tua yang hilang atau tergores (*1D image inpainting*) menggunakan piksel tetangga yang sehat.
3. Menganalisis batas derajat polinomial optimal agar rekonstruksi halus tanpa terjadi osilasi liar pada tepi goresan.

---

### Topik 7: Deteksi Garis Marka Jalan (*Lane Detection*) Berbasis Regresi Linier dan Polinomial Orde 2
*Materi: Regresi & Fitting Kurva*

**Rumusan Masalah:**
1. Bagaimana cara merumuskan koordinat piksel marka jalan $(x_i, y_i)$ ke dalam sistem persamaan normal kuadrat terkecil (*Least Squares Normal Equation*)?
2. Bagaimana perbandingan kecocokan kurva (*goodness of fit* / $R^2$) antara Regresi Linier (derajat 1) untuk jalan lurus versus Regresi Polinomial (derajat 2) untuk jalan menikung?
3. Bagaimana ketahanan model regresi terhadap pencilan (*outliers*) akibat bayangan pohon atau aspal rusak?

**Tujuan:**
1. Mengimplementasikan algoritma Regresi Linier dan Regresi Polinomial kuadrat terkecil secara analitik tanpa library machine learning.
2. Membangun modul deteksi marka jalan otomatis yang mampu memplot garis panduan lintasan mobil otonom pada citra jalan raya.
3. Mengevaluasi nilai Mean Squared Error (MSE) dan koefisien determinasi $R^2$ dari garis marka yang diprediksi.

---

### Topik 8: Prediksi Tren Deret Waktu & Deteksi Anomali Data Sensor
*Materi: Regresi & Ekstrapolasi*

**Rumusan Masalah:**
1. Bagaimana cara menerapkan regresi polinomial kuadrat terkecil untuk memodelkan tren historis data deret waktu (*time series*, misal suhu ruangan atau lalu lintas jaringan)?
2. Bagaimana keandalan hasil ekstrapolasi nilai masa depan ketika derajat polinomial divariasikan dari linier, kuadratik, hingga kubik?
3. Bagaimana memanfaatkan batas pita galat residu regresi ($\pm 2\sigma$) untuk mendeteksi data anomali secara otomatis?

**Tujuan:**
1. Mengembangkan script fitting kurva regresi polinomial dan ekstrapolasi nilai masa depan (*future forecasting*).
2. Menganalisis bahaya *overfitting* saat ekstrapolasi menggunakan polinomial berderajat tinggi di luar rentang data latih.
3. Membangun sistem deteksi pencilan/anomali data sensor berbasis batas toleransi residu regresi numerik.

---

### Topik 9: Deteksi Tepi Citra (*Edge Detection: Sobel, Prewitt, Roberts*)
*Materi: Turunan Numerik*

**Rumusan Masalah:**
1. Bagaimana cara menurunkan operator gradien citra horisontal dan vertikal menggunakan skema turunan numerik beda terpusat (*central difference*) dan beda maju (*forward difference*)?
2. Bagaimana perbandingan ketajaman kontur tepi dan kontinuitas garis yang dihasilkan oleh operator Sobel, Prewitt, dan Roberts?
3. Mengapa operator Sobel lebih tahan terhadap gangguan derau (*noise*) dibandingkan operator Prewitt dan Roberts secara matematis?

**Tujuan:**
1. Mengimplementasikan operasi konvolusi 2D dan ketiga operator turunan numerik (Sobel, Prewitt, Roberts) secara mandiri (*from scratch*).
2. Membandingkan performa ketiga operator pada berbagai jenis citra uji (citra sintetis, foto alami, dan citra terdistorsi derau Gaussian).
3. Menganalisis pengaruh pemilihan nilai ambang batas (*thresholding*) terhadap ketebalan garis tepi yang terdeteksi.

---

### Topik 10: Pengukuran Luas Area Objek Tak Beraturan Menggunakan Integrasi Numerik Trapezoida & Simpson
*Materi: Integrasi Numerik*

**Rumusan Masalah:**
1. Bagaimana cara mengekstrak koordinat batas kontur atas $y_{\text{atas}}(x)$ dan kontur bawah $y_{\text{bawah}}(x)$ objek tidak beraturan (misal daun, danau, atau luka medis) dari citra biner?
2. Bagaimana cara memformulasikan perhitungan luas area objek sebagai integral tentu $\int_a^b (y_{\text{atas}} - y_{\text{bawah}}) \, dx$ menggunakan Kaidah Trapezoida dan Kaidah Simpson 1/3?
3. Bagaimana perbandingan galat estimasi luas dan laju konvergensi antara Kaidah Trapezoida ($O(h^2)$) dan Kaidah Simpson ($O(h^4)$) terhadap luas piksel sebenarnya (*ground truth*)?

**Tujuan:**
1. Mengimplementasikan algoritma integrasi numerik Kaidah Trapesium dan Kaidah Simpson 1/3 secara mandiri.
2. Membangun program pengukuran luas objek visual 2D tak beraturan dari input citra digital.
3. Menganalisis pengaruh jumlah partisi kisi (*step size* $h$) terhadap akurasi perhitungan luas area.

---

### Topik 11: Evaluasi Metrik Klasifikasi Machine Learning (*AUC-ROC*) dengan Integrasi Trapesium & Simpson
*Materi: Integrasi Numerik*

**Rumusan Masalah:**
1. Bagaimana cara menyusun pasangan titik koordinat kurva ROC (*False Positive Rate* vs *True Positive Rate*) dari hasil prediksi probabilitas model klasifikasi?
2. Bagaimana cara menghitung nilai *Area Under Curve* (AUC) secara numerik menggunakan Kaidah Trapezoida dan Kaidah Simpson?
3. Mengapa Kaidah Trapesium lebih umum digunakan pada kurva ROC dengan jarak interval $\Delta x$ yang tidak seragam dibandingkan Kaidah Simpson standar?

**Tujuan:**
1. Mengimplementasikan algoritma integrasi numerik interval tak seragam (*unevenly spaced trapezoidal rule*) untuk evaluasi kurva ROC.
2. Menghitung nilai skor metrik AUC secara mandiri tanpa menggunakan pustaka `sklearn.metrics.roc_auc_score`.
3. Membandingkan nilai metrik AUC pada model klasifikasi dengan performa tinggi ($AUC > 0.9$), sedang ($AUC \approx 0.7$), dan model acak ($AUC \approx 0.5$).

---

### Topik 12: Simulasi Lintasan Gerak Proyektil Terpengaruh Gesekan Udara
*Materi: Persamaan Diferensial Biasa (PDB)*

**Rumusan Masalah:**
1. Bagaimana memodelkan gerak peluru dua dimensi dengan hambatan udara non-linier ke dalam sistem persamaan diferensial biasa orde-1?
2. Bagaimana perbandingan akurasi lintasan, galat posisi jatuh, dan kestabilan numerik antara Metode Euler, Metode Heun, dan Metode Runge-Kutta Orde 4 (RK4)?
3. Bagaimana pengaruh variasi ukuran langkah waktu ($\Delta t$) terhadap akumulasi galat pada metode Euler dan RK4?

**Tujuan:**
1. Mengembangkan program simulasi numerik lintasan proyektil 2D berbasis penyelesaian PDB tanpa fungsi solver otomatis.
2. Membandingkan kurva lintasan fisik $(x, y)$ yang dihasilkan oleh metode Euler, Heun, dan RK4 pada berbagai variasi step time $\Delta t$.
3. Menentukan sudut elevasi tembakan optimal untuk mencapai jarak jangkau maksimum saat memperhitungkan gesekan udara.
