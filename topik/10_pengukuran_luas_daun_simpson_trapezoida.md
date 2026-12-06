# Spesifikasi Tugas Besar: Topik 10
## Pengukuran Luas Area Objek Tak Beraturan (Daun / Danau / Luka Medis) Menggunakan Integrasi Numerik Trapezoida & Simpson

---

## 📌 Identitas Topik
- **Materi Silabus**: Integrasi Numerik (Kaidah Trapezoida Komposit & Kaidah Simpson 1/3 Komposit)
- **Bidang Aplikasi**: Computer Vision / Pengolahan Citra Digital Terapan
- **Tingkat Kesulitan**: Mudah – Sedang
- **Target Luaran**: Script penghitung luas objek visual *from scratch*, visualisasi pias-pias integrasi numerik pada citra, tabel komparasi Trapezoida vs Simpson, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Dalam aplikasi pertanian modern (menghitung luas daun untuk estimasi fotosintesis) atau medis (menghitung luas luka/tumor kulit dari foto klinis), kita sering perlu menghitung luas objek 2D dengan batas tepi yang bergelombang dan tidak beraturan.

Setelah objek dipisahkan dari latar belakang (segmentasi biner), batas kontur objek dapat dinyatakan sebagai fungsi batas atas $y_{\text{atas}}(x)$ dan batas bawah $y_{\text{bawah}}(x)$ di sepanjang sumbu horizontal dari $x = a$ hingga $x = b$.

Tinggi vertikal objek pada posisi $x$ adalah selisih fungsi batas:
$$h(x) = y_{\text{atas}}(x) - y_{\text{bawah}}(x)$$

Luas total objek adalah integral tentu:
$$A = \int_a^b h(x) \, dx$$

Mahasiswa mengimplementasikan dan membandingkan dua metode integrasi numerik dengan membagi interval $[a, b]$ menjadi $n$ pias dengan lebar langkah $\Delta x = \frac{b - a}{n}$:

1. **Kaidah Trapezoida Komposit**:
   $$A_{\text{Trap}} = \frac{\Delta x}{2} \left[ h(x_0) + 2 \sum_{i=1}^{n-1} h(x_i) + h(x_n) \right], \quad \text{Galat: } O(\Delta x^2)$$
2. **Kaidah Simpson 1/3 Komposit** ($n$ genap):
   $$A_{\text{Simp}} = \frac{\Delta x}{3} \left[ h(x_0) + 4 \sum_{i=1, 3, \dots}^{n-1} h(x_i) + 2 \sum_{j=2, 4, \dots}^{n-2} h(x_j) + h(x_n) \right], \quad \text{Galat: } O(\Delta x^4)$$

Nilai luas numerik dalam piksel kuadrat dapat dikonversi ke satuan metrik nyata ($\text{cm}^2$) jika citra menyertakan koin atau penggaris sebagai skala referensi:
$$\text{Luas}_{\text{cm}^2} = A_{\text{piksel}} \times \left( \frac{\text{Panjang Nyata (cm)}}{\text{Panjang Skala (piksel)}} \right)^2$$

Sebagai *ground truth* pembanding, luas piksel dihitung langsung dengan menghitung jumlah piksel putih objek secara eksak: $A_{\text{eksak}} = \sum \text{piksel}_{\text{putih}}$.

---

## ❓ Rumusan Masalah
1. Bagaimana cara mengekstrak koordinat batas kontur atas $y_{\text{atas}}(x)$ dan kontur bawah $y_{\text{bawah}}(x)$ objek tidak beraturan (misal daun, danau, atau luka medis) dari citra biner?
2. Bagaimana cara memformulasikan perhitungan luas area objek sebagai integral tentu $\int_a^b (y_{\text{atas}} - y_{\text{bawah}}) \, dx$ menggunakan Kaidah Trapezoida dan Kaidah Simpson 1/3?
3. Bagaimana perbandingan galat estimasi luas dan laju konvergensi antara Kaidah Trapezoida ($O(h^2)$) dan Kaidah Simpson ($O(h^4)$) terhadap luas piksel sebenarnya (*ground truth*)?

---

## 🎯 Tujuan Proyek
1. Mengimplementasikan algoritma integrasi numerik Kaidah Trapesium dan Kaidah Simpson 1/3 secara mandiri.
2. Membangun program pengukuran luas objek visual 2D tak beraturan dari input citra digital.
3. Menganalisis pengaruh jumlah partisi kisi (*step size* $h$) terhadap akurasi perhitungan luas area.

---

## 🧪 Rancangan Eksperimen
1. **Data Uji**: Foto daun tanaman di atas kertas putih bergaris penggaris, citra danau dari peta satelit, atau objek geometris tertutup.
2. **Eksperimen**:
   - Variasikan jumlah pias integrasi: $n \in \{10, 20, 50, 100, 200, 500\}$.
   - Plot kurva galat $|A_{\text{numerik}} - A_{\text{eksak}}|$ terhadap jumlah pias $n$ pada skala log-log untuk membuktikan kemiringan laju penurunan galat.
   - Gambarkan pias-pias trapesium dan parabola secara visual di atas citra objek.

---

## 💡 Rekomendasi Judul Laporan
> **"Penerapan Kaidah Integrasi Numerik Trapezoida dan Simpson 1/3 untuk Pengukuran Luas Area Daun Berbasis Citra Digital"**
