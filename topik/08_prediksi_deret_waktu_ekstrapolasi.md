# Spesifikasi Tugas Besar: Topik 08
## Prediksi Tren Deret Waktu & Deteksi Anomali Data Sensor Menggunakan Regresi Polinomial & Ekstrapolasi

---

## 📌 Identitas Topik
- **Materi Silabus**: Regresi & Ekstrapolasi (Least Squares Polynomial & Residual Analysis)
- **Bidang Aplikasi**: Machine Learning / Data Science / IoT Terapan
- **Tingkat Kesulitan**: Mudah – Sedang
- **Target Luaran**: Script analisis data deret waktu, kurva tren dan batas anomali $\pm 2\sigma$, tabel akurasi prediksi masa depan, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Pada sistem pemantauan lingkungan berbasis Internet of Things (IoT) atau server data center, data sensor (seperti suhu prosesor, konsumsi daya listrik, atau jumlah pengunjung) dicatat secara berkala terhadap waktu:

$$\{(t_1, y_1), (t_2, y_2), \dots, (t_m, y_m)\}$$

1. **Pemodelan Tren Polinomial**:
   Data historis dimodelkan dengan polinomial kuadrat terkecil derajat $d \in \{1, 2, 3\}$:
   $$\hat{y}(t) = \sum_{j=0}^d a_j t^j$$
   di mana koefisien $a_j$ diperoleh melalui penyelesaian sistem persamaan normal $X^T X \mathbf{a} = X^T \mathbf{y}$ menggunakan Eliminasi Gauss.
2. **Ekstrapolasi Nilai Masa Depan**:
   Nilai data pada waktu mendatang $t_{\text{pred}} > t_m$ diproyeksikan dengan mengevaluasi $\hat{y}(t_{\text{pred}})$.
   Mahasiswa menganalisis bahaya *overfitting*: jika digunakan polinomial derajat tinggi ($d \ge 4$), kurva fitting di dalam data latih terlihat sangat rapat, namun nilai ekstrapolasi di luar rentang data latih akan meledak secara tidak realistis.
3. **Deteksi Anomali Berbasis Galat Residu Numerik**:
   Galat residu dihitung untuk setiap titik historis: $e_i = y_i - \hat{y}(t_i)$.
   Deviasi standar residu:
   $$s_e = \sqrt{\frac{1}{m - (d + 1)} \sum_{i=1}^m e_i^2}$$
   Sebuah data sensor baru dinyatakan sebagai **anomali / kerusakan sensor** jika berada di luar batas selang kepercayaan 95%:
   $$|y_{\text{baru}} - \hat{y}(t_{\text{baru}})| > 2 \cdot s_e$$

---

## ❓ Rumusan Masalah
1. Bagaimana cara menerapkan regresi polinomial kuadrat terkecil untuk memodelkan tren historis data deret waktu (*time series*, misal suhu ruangan atau lalu lintas jaringan)?
2. Bagaimana keandalan hasil ekstrapolasi nilai masa depan ketika derajat polinomial divariasikan dari linier, kuadratik, hingga kubik?
3. Bagaimana memanfaatkan batas pita galat residu regresi ($\pm 2\sigma$) untuk mendeteksi data anomali secara otomatis?

---

## 🎯 Tujuan Proyek
1. Mengembangkan script fitting kurva regresi polinomial dan ekstrapolasi nilai masa depan (*future forecasting*).
2. Menganalisis bahaya *overfitting* saat ekstrapolasi menggunakan polinomial berderajat tinggi di luar rentang data latih.
3. Membangun sistem deteksi pencilan/anomali data sensor berbasis batas toleransi residu regresi numerik.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Dataset publik suhu cuaca harian, beban lalu lintas CPU server, atau data konsumsi listrik bulanan (minimal 100 titik data).
2. **Eksperimen**:
   - Bagi data menjadi: 80% data latih dan 20% data uji masa depan.
   - Bandingkan galat prediksi ekstrapolasi (Mean Absolute Percentage Error / MAPE) antara derajat $d = 1, 2, 3, 5$.
   - Buat plot pita anomali hijau ($\hat{y} \pm 2s_e$) dan tandai titik-titik anomali merah yang melompat keluar pita.

---

## 💡 Rekomendasi Judul Laporan
> **"Analisis Tren Deret Waktu dan Deteksi Anomali Data Sensor Menggunakan Regresi Polinomial Kuadrat Terkecil dan Ekstrapolasi Numerik"**
