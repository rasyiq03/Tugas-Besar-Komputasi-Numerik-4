# 02. Rubrik Penilaian Tugas Besar Komputasi Numerik

**Mata Kuliah**: Komputasi Numerik  
**Bobot Total**: 100 Poin  

---

## 📋 Tabel Rubrik Penilaian Utama

| No | Aspek Penilaian | Bobot | Kriteria Evaluasi | Rentang Skor |
|:--:|:----------------|:-----:|:------------------|:------------:|
| **1** | **Pemahaman Konsep Numerik** | **25%** | Ketepatan formulasi matematis, penurunan rumus numerik, pemahaman aproksimasi, analisis stabilitas, kelebihan dan kelemahan metode. | 0 – 25 |
| **2** | **Implementasi Kode Program** | **25%** | Kode berjalan tanpa kendala, modular (fungsi/class jelas), clean code, penamaan variabel bermakna, komentar penjelas, implementasi algoritma numerik dari dasar (*from scratch*). | 0 – 25 |
| **3** | **Eksperimen & Analisis** | **20%** | Kedalaman variasi parameter (step size, iterasi, learning rate, kernel), analisis error (MSE, MAE, galat relatif), perbandingan metode, pembahasan fenomena komputasi. | 0 – 20 |
| **4** | **Visualisasi & Penyajian Hasil** | **15%** | Kualitas gambar/grafik (label sumbu, legenda, judul, resolusi), grafik perbandingan sebelum/sesudah, visualisasi konvergensi/galat yang informatif. | 0 – 15 |
| **5** | **Kualitas Laporan Ilmiah** | **10%** | Struktur laporan lengkap sesuai panduan, tata bahasa baku (Bahasa Indonesia yang baik), konsistensi sitasi dan daftar pustaka, pembahasan yang komprehensif. | 0 – 10 |
| **6** | **Presentasi & Demo Program** | **5%** | Kelancaran pemaparan, pembagian tugas anggota kelompok yang merata, penguasaan materi saat tanya-jawab, keberhasilan live-demo program. | 0 – 5 |

---

## 🔍 Deskriptor Rinci Penilaian per Aspek

### Aspek 1: Pemahaman Konsep Numerik (Bobot 25 Poin)
- **22 – 25 (Sangat Baik)**: Konsep numerik dipahami secara mendalam; rumus, penurunan aproksimasi, orde galat, dan syarat konvergensi dijelaskan dengan tepat dan terhubung langsung dengan kode.
- **18 – 21 (Baik)**: Konsep dasar dan rumus numerik benar, namun penjelasan tentang galat atau batas stabilitas masih bersifat teoritis umum.
- **12 – 17 (Cukup)**: Menuliskan rumus numerik tetapi kurang memahami mekanisme kerja aproksimasi di balik metode tersebut.
- **0 – 11 (Kurang)**: Terjadi miskonsepsi matematis yang mendasar; tidak mampu menjelaskan rumus yang digunakan.

### Aspek 2: Implementasi Kode (Bobot 25 Poin)
- **22 – 25 (Sangat Baik)**: Kode dibangun *from scratch*, modular, efisien (memanfaatkan operasi vektorisasi jika menggunakan Python), terdokumentasi rapi, bebas bug, dan penanganan edge case baik.
- **18 – 21 (Baik)**: Kode berjalan lancar dan benar secara numerik, namun struktur modularisasi masih bisa dioptimalkan.
- **12 – 17 (Cukup)**: Kode berjalan tetapi masih mengandalkan sebagian besar fungsi library instan (*black-box*) atau terdapat bagian kode yang kurang efisien/redundant.
- **0 – 11 (Kurang)**: Kode mengalami error saat dijalankan, tidak terstruktur, atau copy-paste tanpa pemahaman.

### Aspek 3: Eksperimen & Analisis (Bobot 20 Poin)
- **18 – 20 (Sangat Baik)**: Eksperimen dirancang sistematis dengan variasi parameter yang terukur; analisis galat kuantitatif (MSE/PSNR/relatif) disajikan mendalam dan dikorelasikan dengan teori numerik.
- **14 – 17 (Baik)**: Ada perbandingan parameter dan metode, namun analisis pembahasan fenomena galat masih kurang mendalam.
- **9 – 13 (Cukup)**: Eksperimen minim, hanya mencoba 1–2 parameter tanpa komparasi atau analisis galat yang berarti.
- **0 – 8 (Kurang)**: Tidak ada pengujian variasi parameter; tidak ada metrik evaluasi numerik.

### Aspek 4: Visualisasi & Hasil (Bobot 15 Poin)
- **13 – 15 (Sangat Baik)**: Visualisasi sangat profesional, informatif, grafik konvergensi/perbandingan memiliki label, satuan, skala, dan legenda yang jelas serta mendukung kesimpulan.
- **10 – 12 (Baik)**: Visualisasi cukup lengkap dan jelas, namun ada beberapa elemen keterangan grafik yang terlewat.
- **6 – 9 (Cukup)**: Grafik atau citra hasil beresolusi rendah, label tidak lengkap, atau sulit diinterpretasi pembaca.
- **0 – 5 (Kurang)**: Tidak ada visualisasi hasil yang relevan.

### Aspek 5: Laporan (Bobot 10 Poin)
- **9 – 10 (Sangat Baik)**: Format sesuai pedoman baku Polban, bahasa akademik mengalir, bab tersusun logis, tidak ada plagiarisme, sitasi referensi primer valid.
- **7 – 8 (Baik)**: Struktur laporan lengkap, terdapat sedikit kesalahan penulisan/tata letak.
- **4 – 6 (Cukup)**: Bagian laporan tidak lengkap (misal: analisis minim, bab metodologi tidak jelas), sitasi minim.
- **0 – 3 (Kurang)**: Laporan tidak rapi, tidak mengikuti format pedoman, atau terindikasi plagiasi tinggi.

### Aspek 6: Presentasi & Demo (Bobot 5 Poin)
- **5 (Sangat Baik)**: Presentasi tepat waktu, pembagian kerja nyata di antara anggota tim, demonstrasi program sukses tanpa kendala, percaya diri menjawab pertanyaan penguji.
- **4 (Baik)**: Demo program berjalan baik, namun salah satu anggota kurang menguasai materi tanya-jawab.
- **2 – 3 (Cukup)**: Demo program mengalami kendala teknis kecil, pembagian pemaparan tidak merata.
- **0 – 1 (Kurang)**: Tidak siap presentasi; program tidak dapat didemokan.

---

## 📝 Lembar Rekapitulasi Nilai (Untuk Dosen / Penilai)

```
Kelompok           : _______________________________
Kelas / Anggota    : 1. ____________________ (NIM: __________)
                     2. ____________________ (NIM: __________)
                     3. ____________________ (NIM: __________)
Topik Tugas Besar  : _______________________________

+----+----------------------------------+-------+---------------+
| No | Aspek Penilaian                  | Bobot | Skor Diperoleh|
+----+----------------------------------+-------+---------------+
| 1  | Pemahaman Konsep Numerik         |  25%  |               |
| 2  | Implementasi Kode Program        |  25%  |               |
| 3  | Eksperimen & Analisis            |  20%  |               |
| 4  | Visualisasi & Penyajian Hasil    |  15%  |               |
| 5  | Kualitas Laporan Ilmiah          |  10%  |               |
| 6  | Presentasi & Demo Program        |   5%  |               |
+----+----------------------------------+-------+---------------+
| TOTAL NILAI AKHIR (Skala 0 - 100)             |               |
+-----------------------------------------------+---------------+

Catatan Evaluator:
_________________________________________________________________
_________________________________________________________________

Penilai: _______________________      Tanda Tangan: _____________
```
