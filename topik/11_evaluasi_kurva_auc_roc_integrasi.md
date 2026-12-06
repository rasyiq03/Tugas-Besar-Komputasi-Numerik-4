# Spesifikasi Tugas Besar: Topik 11
## Evaluasi Metrik Klasifikasi Machine Learning (AUC-ROC) dengan Kaidah Integrasi Trapesium & Simpson

---

## 📌 Identitas Topik
- **Materi Silabus**: Integrasi Numerik (Kaidah Trapesium Interval Tak Seragam & Kaidah Simpson)
- **Bidang Aplikasi**: Machine Learning / Evaluasi Model Klasifikasi
- **Tingkat Kesulitan**: Mudah
- **Target Luaran**: Script kalkulator kurva ROC & metrik AUC *from scratch*, visualisasi bidang arsiran AUC, tabel komparasi nilai AUC antar-model, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Dalam evaluasi performa model klasifikasi Machine Learning (misal klasifikasi email spam, deteksi penyakit medis, atau pendeteksi penipuan transaksi), akurasi standar seringkali menyesatkan jika data tidak seimbang (*imbalanced data*).

Metrik standar emas yang digunakan adalah **Kurva ROC (*Receiver Operating Characteristic*)** yang memplot hubungan antara:
- Sumbu X: *False Positive Rate* (FPR) = $\frac{\text{FP}}{\text{FP} + \text{TN}}$
- Sumbu Y: *True Positive Rate* (TPR / Recall) = $\frac{\text{TP}}{\text{TP} + \text{FN}}$

Ketika threshold klasifikasi digeser dari 1.0 ke 0.0, dihasilkan sekumpulan titik koordinat diskrit yang terurut:
$$(x_0, y_0), (x_1, y_1), \dots, (x_n, y_n)$$
di mana $x_0 = 0, y_0 = 0$ dan $x_n = 1, y_n = 1$.

Skor performa model dinyatakan oleh **Luas di Bawah Kurva ROC (*Area Under the Curve* / AUC)**:
$$\text{AUC} = \int_0^1 \text{TPR}(\text{FPR}) \, d(\text{FPR})$$

Karena titik-titik FPR tidak berjarak seragam ($\Delta x_i = x_{i+1} - x_i$ bervariasi), mahasiswa mengimplementasikan **Kaidah Trapesium untuk Interval Tak Seragam (*Non-Uniform Trapezoidal Rule*)**:

$$\text{AUC}_{\text{Trap}} = \sum_{i=0}^{n-1} \left( \frac{y_i + y_{i+1}}{2} \right) \cdot (x_{i+1} - x_i)$$

Nilai AUC berada pada rentang $[0.5, 1.0]$:
- $\text{AUC} = 1.0$: Model klasifikasi sempurna (*perfect classifier*).
- $\text{AUC} \approx 0.8 - 0.9$: Model memiliki daya pembeda yang sangat baik.
- $\text{AUC} = 0.5$: Model sama saja dengan menebak acak / lempar koin (*random guessing*).

Mahasiswa juga mengeksplorasi teknik interpolasi spline untuk membuat titik berjarak seragam agar dapat diintegrasikan dengan **Kaidah Simpson 1/3**.

---

## ❓ Rumusan Masalah
1. Bagaimana cara menyusun pasangan titik koordinat kurva ROC (*False Positive Rate* vs *True Positive Rate*) dari hasil prediksi probabilitas model klasifikasi?
2. Bagaimana cara menghitung nilai *Area Under Curve* (AUC) secara numerik menggunakan Kaidah Trapezoida dan Kaidah Simpson?
3. Mengapa Kaidah Trapesium lebih umum digunakan pada kurva ROC dengan jarak interval $\Delta x$ yang tidak seragam dibandingkan Kaidah Simpson standar?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan algoritma integrasi numerik interval tak seragam (*unevenly spaced trapezoidal rule*) untuk evaluasi kurva ROC.
2. Menghitung nilai skor metrik AUC secara mandiri tanpa menggunakan pustaka `sklearn.metrics.roc_auc_score`.
3. Membandingkan nilai metrik AUC pada model klasifikasi dengan performa tinggi ($AUC > 0.9$), sedang ($AUC \approx 0.7$), dan model acak ($AUC \approx 0.5$).

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Tiga berkas CSV luaran probabilitas prediksi model: Model A (Sangat Baik), Model B (Sedang), dan Model C (Klasifikasi Acak).
2. **Eksperimen**:
   - Gambar kurva ROC lengkap dengan arsiran warna di bawah kurva yang menunjukkan nilai AUC.
   - Bandingkan hasil skor AUC buatan sendiri dengan hasil fungsi bawaan `sklearn.metrics.roc_auc_score` untuk memvalidasi presisi numerik hingga 6 digit desimal.
   - Evaluasi perbedaan nilai AUC saat jumlah titik threshold divariasikan dari 10, 50, hingga 500 titik.

---

## 💡 Rekomendasi Judul Laporan
> **"Implementasi Integrasi Numerik Kaidah Trapesium untuk Komputasi Metrik Evaluasi Area Under Curve (AUC-ROC) pada Model Klasifikasi Biner"**
