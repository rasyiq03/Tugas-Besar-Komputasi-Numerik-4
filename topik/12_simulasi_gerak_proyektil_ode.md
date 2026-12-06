# Spesifikasi Tugas Besar: Topik 12
## Simulasi Lintasan Gerak Proyektil Terpengaruh Gesekan Udara Menggunakan Metode PDB Euler, Heun, dan Runge-Kutta 4

---

## 📌 Identitas Topik
- **Materi Silabus**: Persamaan Diferensial Biasa / PDB (Metode Euler, Heun / RK2, Runge-Kutta Orde 4 / RK4)
- **Bidang Aplikasi**: Fisika Komputasi / Pemrograman Game & Grafika Komputer
- **Tingkat Kesulitan**: Sedang
- **Target Luaran**: Program simulator gerak peluru 2D *from scratch*, visualisasi animasi/grafik perbandingan lintasan ketiga metode, analisis kestabilan $\Delta t$, dan laporan proyek.

---

## 🔬 Konsep Komputasi Numerik

Pada fisika sekolah menengah tanpa gesekan udara, lintasan peluru berbentuk parabola simetris analitik. Namun, pada dunia nyata dan game fisika realistis, gerak peluru dipengaruhi oleh hambatan gesekan udara (*aerodynamic drag force*) yang berlawanan dengan arah gerak:

$$\mathbf{F}_{\text{drag}} = -\frac{1}{2} C_d \rho A v \cdot \mathbf{v}$$

Hukum Newton II menghasilkan sistem persamaan diferensial biasa (PDB) orde-2 non-linier.
Dengan mendefinisikan 4 variabel status: posisi horizontal $x(t)$, posisi vertikal $y(t)$, kecepatan horizontal $v_x(t)$, dan kecepatan vertikal $v_y(t)$, sistem dapat diubah menjadi **sistem 4 PDB orde-1**:

$$\frac{dx}{dt} = v_x, \quad \frac{dy}{dt} = v_y$$

$$\frac{dv_x}{dt} = -\frac{k}{m} v \cdot v_x$$

$$\frac{dv_y}{dt} = -g - \frac{k}{m} v \cdot v_y$$

di mana kelajuan skalar adalah $v = \sqrt{v_x^2 + v_y^2}$ dan $k = \frac{1}{2} C_d \rho A$.

Mahasiswa mengimplementasikan dan membandingkan 3 metode integrasi numerik langkah demi langkah dengan *step size* $\Delta t$:
1. **Metode Euler (Orde 1)**:
   $$x_{n+1} = x_n + \Delta t \cdot v_{x, n}, \quad v_{x, n+1} = v_{x, n} + \Delta t \cdot a_{x, n}$$
   Galat global: $O(\Delta t)$. Bersifat kasar dan mudah tidak stabil jika $\Delta t$ besar.
2. **Metode Heun / RK2 (Prediktor-Korektor Orde 2)**:
   Menghitung perkiraan titik depan dengan Euler, lalu mengoreksinya menggunakan rata-rata kemiringan di awal dan akhir langkah. Galat global: $O(\Delta t^2)$.
3. **Metode Runge-Kutta Orde 4 (RK4)**:
   Mengevaluasi 4 nilai lereng ($k_1, k_2, k_3, k_4$) pada awal, tengah, dan akhir interval $\Delta t$.
   Galat global: $O(\Delta t^4)$. Sangat presisi dan stabil untuk mensimulasikan dinamika objek.

---

## ❓ Rumusan Masalah
1. Bagaimana memodelkan gerak peluru dua dimensi dengan hambatan udara non-linier ke dalam sistem persamaan diferensial biasa orde-1?
2. Bagaimana perbandingan akurasi lintasan, galat posisi jatuh, dan kestabilan numerik antara Metode Euler, Metode Heun, dan Metode Runge-Kutta Orde 4 (RK4)?
3. Bagaimana pengaruh variasi ukuran langkah waktu ($\Delta t$) terhadap akumulasi galat pada metode Euler dan RK4?

---

## 🎯 Tujuan Proyek
1. Mengembangkan program simulasi numerik lintasan proyektil 2D berbasis penyelesaian PDB tanpa fungsi solver otomatis.
2. Membandingkan kurva lintasan fisik $(x, y)$ yang dihasilkan oleh metode Euler, Heun, dan RK4 pada berbagai variasi step time $\Delta t$.
3. Menentukan sudut elevasi tembakan optimal untuk mencapai jarak jangkau maksimum saat memperhitungkan gesekan udara.

---

## 🧪 Rancangan Eksperimen
1. **Parameter Fisis**: Peluru meriam (massa $m = 10\text{ kg}$, $C_d = 0.47$, $A = 0.01\text{ m}^2$, $\rho = 1.2\text{ kg/m}^3$, kecepatan awal $v_0 = 100\text{ m/s}$).
2. **Eksperimen**:
   - Bandingkan lintasan proyektil di ruang hampa (analitik) vs di udara berhambatan (numerik).
   - Variasikan ukuran langkah $\Delta t \in \{1.0, 0.5, 0.1, 0.01\}$ detik untuk mendemonstrasikan galat akumulasi metode Euler.
   - Variasikan sudut elevasi $\theta \in [15^\circ, 75^\circ]$ dengan step $5^\circ$ untuk membuktikan bahwa sudut tembak terjauh pada udara riil bergeser dari $45^\circ$ menjadi $\approx 35^\circ - 38^\circ$.

---

## 💡 Rekomendasi Judul Laporan
> **"Simulasi Numerik Dinamika Gerak Proyektil Berhambatan Udara Menggunakan Metode Euler, Heun, dan Runge-Kutta Orde 4"**
