# Spesifikasi Tugas Besar: Topik 07
## Deteksi Garis Marka Jalan (Lane Detection for Autonomous Car) Berbasis Regresi Linier & Polinomial

---

## 📌 Identitas Topik
- **Materi Silabus**: Regresi & Fitting Kurva (Linear Regression & Polynomial Least Squares)
- **Bidang Aplikasi**: Computer Vision & Machine Learning (Kendaraan Otonom)
- **Tingkat Kesulitan**: Sedang
- **Target Luaran**: Modul deteksi lintasan marka jalan, kurva fitting marka jalan, overlay grafik pada video/gambar jalan, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Pada sistem kendali mobil otonom (*self-driving car*), kamera depan memantau garis marka jalan untuk menjaga mobil tetap berada di tengah jalur (*lane keeping*).

Setelah dilakukan deteksi warna putih/kuning dan filtering tepi sederhana, diperoleh sekumpulan titik koordinat piksel marka jalan:
$$\{(x_1, y_1), (x_2, y_2), \dots, (x_m, y_m)\}$$
di mana $y$ merepresentasikan jarak pandang vertikal (ke depan) dan $x$ adalah posisi horizontal di jalan.

Mahasiswa mengimplementasikan dua model regresi berbasis metode Kuadrat Terkecil (*Least Squares*):
1. **Regresi Linier Orde-1 (Jalan Lurus)**:
   $$x = a_0 + a_1 y$$
   Koefisien dicari dengan memecahkan Sistem Persamaan Normal $2 \times 2$:
   $$\begin{bmatrix} m & \sum y_i \\ \sum y_i & \sum y_i^2 \end{bmatrix} \begin{bmatrix} a_0 \\ a_1 \end{bmatrix} = \begin{bmatrix} \sum x_i \\ \sum x_i y_i \end{bmatrix}$$
2. **Regresi Polinomial Kuadratik Orde-2 (Jalan Menikung)**:
   $$x = a_0 + a_1 y + a_2 y^2$$
   Koefisien dicari dengan memecahkan Sistem Persamaan Normal $3 \times 3$:
   $$\begin{bmatrix} m & \sum y_i & \sum y_i^2 \\ \sum y_i & \sum y_i^2 & \sum y_i^3 \\ \sum y_i^2 & \sum y_i^3 & \sum y_i^4 \end{bmatrix} \begin{bmatrix} a_0 \\ a_1 \\ a_2 \end{bmatrix} = \begin{bmatrix} \sum x_i \\ \sum x_i y_i \\ \sum x_i^2 y_i \end{bmatrix}$$

Sistem persamaan normal diselesaikan secara eksak menggunakan metode **Eliminasi Gauss**.
Kualitas fitting kurva dievaluasi menggunakan koefisien determinasi:
$$R^2 = 1 - \frac{\sum (x_i - \hat{x}_i)^2}{\sum (x_i - \bar{x})^2}$$

Garis kurva yang dihasilkan kemudian digambar (*overlay*) di atas foto jalan raya untuk menunjukkan jalur berkendara yang aman.

---

## ❓ Rumusan Masalah
1. Bagaimana cara merumuskan koordinat piksel marka jalan $(x_i, y_i)$ ke dalam sistem persamaan normal kuadrat terkecil (*Least Squares Normal Equation*)?
2. Bagaimana perbandingan kecocokan kurva (*goodness of fit* / $R^2$) antara Regresi Linier (derajat 1) untuk jalan lurus versus Regresi Polinomial (derajat 2) untuk jalan menikung?
3. Bagaimana ketahanan model regresi terhadap pencilan (*outliers*) akibat bayangan pohon atau aspal rusak?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan algoritma Regresi Linier dan Regresi Polinomial kuadrat terkecil secara analitik tanpa library machine learning.
2. Membangun modul deteksi marka jalan otomatis yang mampu memplot garis panduan lintasan mobil otonom pada citra jalan raya.
3. Mengevaluasi nilai Mean Squared Error (MSE) dan koefisien determinasi $R^2$ dari garis marka yang diprediksi.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Foto jalan raya lurus (jalan tol) dan jalan raya dengan tikungan tajam (berkelok).
2. **Eksperimen**:
   - Bandingkan nilai $R^2$ antara regresi linier vs kuadratik pada jalan menikung.
   - Analisis galat residual $(x_i - \hat{x}_i)$ terhadap variasi jumlah titik sampel marka jalan.
   - Visualisasikan garis kurva hijau hasil regresi yang menempel pas di atas garis marka jalan raya.

---

## 💡 Rekomendasi Judul Laporan
> **"Penerapan Regresi Polinomial Metode Kuadrat Terkecil untuk Deteksi Marka Jalan Melengkung pada Sistem Mobil Otonom"**
