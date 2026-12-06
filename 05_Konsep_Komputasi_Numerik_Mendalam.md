# 05. Konsep Komputasi Numerik Terapan (Sesuai Silabus Inti)

Dokumen ini memuat rangkuman konsep dasar, penurunan rumus, analisis galat, dan algoritma untuk **7 materi inti perkuliahan Komputasi Numerik** yang diterapkan langsung pada ke-12 topik tugas besar.

---

## 🗺️ Peta Materi Silabus vs Topik Tugas Besar

```
[1. Persamaan Non-Linier] ──────► Topik 01 (Fisheye Undistort) & Topik 02 (Bimodal Threshold)
[2. Sistem Persamaan Linier] ───► Topik 03 (Perspective CamScanner) & Topik 04 (Color Balancing)
[3. Interpolasi & Ekstrapolasi] ─► Topik 05 (Image Zoom-in) & Topik 06 (Scratch Removal)
[4. Regresi & Curve Fitting] ───► Topik 07 (Lane Detection) & Topik 08 (Trend & Anomaly)
[5. Turunan Numerik] ──────────► Topik 09 (Edge Detection Sobel/Prewitt/Roberts)
[6. Integrasi Numerik] ─────────► Topik 10 (Area Daun/Danau) & Topik 11 (Metrik AUC-ROC)
[7. PDB (Euler, Heun, RK4)] ───► Topik 12 (Simulasi Proyektil Hambatan Udara)
```

---

## 1. Solusi Persamaan Non-Linier
Mencari nilai $x$ sedemikian rupa sehingga $f(x) = 0$.

### 1.1 Metode Bisection (Bagi Dua)
- **Prinsip**: Berdasarkan Teorema Nilai Antara (*Bolzano*). Jika $f(a) \cdot f(b) < 0$, maka terdapat minimal satu akar di dalam interval $[a, b]$.
- **Rumus Titik Tengah**:
  $$c = \frac{a + b}{2}$$
- **Sifat Konvergensi**: Linier dan pasti konvergen (*guaranteed convergence*). Lebar interval pada iterasi ke-$n$ adalah $\frac{b - a}{2^n}$.
- **Galat**: $|x^* - c_n| \le \frac{b - a}{2^{n+1}}$.

### 1.2 Metode Newton-Raphson
- **Prinsip**: Menggunakan pendekatan garis singgung (ekspansi deret Taylor orde-1) di sekitar tebakan $x_n$:
  $$f(x) \approx f(x_n) + f'(x_n)(x - x_n) = 0$$
- **Rumus Iterasi**:
  $$x_{n+1} = x_n - \frac{f(x_n)}{f'(x_n)}$$
- **Sifat Konvergensi**: Kuadratik ($e_{n+1} \approx C e_n^2$), sangat cepat jika tebakan awal $x_0$ dekat dengan akar sejati.
- **Kelemahan**: Divergen jika $f'(x_n) \approx 0$ (turunan mendekati nol / pembagian dengan nol).

### 1.3 Metode Secant
- **Prinsip**: Menghilangkan kebutuhan menghitung turunan analitik $f'(x)$ dengan menggantinya menggunakan beda hingga dua titik:
  $$x_{n+1} = x_n - f(x_n) \frac{x_n - x_{n-1}}{f(x_n) - f(x_{n-1})}$$
- **Sifat Konvergensi**: Superlinier dengan rasio emas $\phi \approx 1.618$.

---

## 2. Solusi Sistem Persamaan Linier (SPL)
Menyelesaikan sistem $n$ persamaan dengan $n$ variabel: $A \mathbf{x} = \mathbf{b}$.

### 2.1 Eliminasi Gauss dengan Partial Pivoting
1. **Triangularisasi Maju (*Forward Elimination*)**: Mengubah matriks augmentasi $[A | \mathbf{b}]$ menjadi matriks segitiga atas $U$.
   - **Partial Pivoting**: Sebelum eliminasi baris ke-$k$, cari elemen dengan nilai absolut terbesar pada kolom $k$ dari baris $k$ hingga $n$:
     $$p = \arg\max_{i \ge k} |a_{i, k}|$$
     Tukar baris ke-$k$ dengan baris ke-$p$. Hal ini mencegah pembagian dengan nol dan meredam penjalaran galat pembulatan (*round-off error*).
   - Pengali (*multiplier*): $m_{i, k} = \frac{a_{i, k}}{a_{k, k}}$.
   - Operasi baris: $R_i \leftarrow R_i - m_{i, k} R_k$.
2. **Substitusi Balik (*Back Substitution*)**:
   $$x_n = \frac{b_n}{a_{n, n}}, \quad x_i = \frac{b_i - \sum_{j=i+1}^n a_{i, j} x_j}{a_{i, i}} \quad (i = n-1, \dots, 1)$$

### 2.2 Dekomposisi LU
Memfaktorkan matriks koefisien $A$ menjadi perkalian dua matriks segitiga: $A = L U$.
- $L$ (*Lower triangular*): Elemen diagonal bernilai 1, elemen bawah memuat pengali $m_{i, k}$.
- $U$ (*Upper triangular*): Matriks segitiga atas hasil eliminasi Gauss.
- **Penyelesaian**:
  1. Pecahkan $L \mathbf{y} = \mathbf{b}$ dengan substitusi maju (*forward substitution*).
  2. Pecahkan $U \mathbf{x} = \mathbf{y}$ dengan substitusi balik (*back substitution*).

### 2.3 Eliminasi Gauss-Jordan
Melakukan eliminasi ke baris bawah dan baris atas secara simultan sehingga matriks $A$ langsung berubah menjadi matriks identitas $I$:
$$[A | \mathbf{b}] \xrightarrow{\text{Gauss-Jordan}} [I | \mathbf{x}]$$
Sangat berguna untuk mencari matriks invers secara langsung: $[A | I] \to [I | A^{-1}]$.

---

## 3. Interpolasi & Ekstrapolasi
Diberikan himpunan $n+1$ titik data $(x_0, y_0), (x_1, y_1), \dots, (x_n, y_n)$.

### 3.1 Interpolasi Bilinear (2D)
Digunakan pada koordinat citra kontinu $(x, y)$ di antara 4 piksel integer tetangga:
$$f(x, y) \approx (1 - \Delta x)(1 - \Delta y) f(0, 0) + \Delta x (1 - \Delta y) f(1, 0) + (1 - \Delta x)\Delta y f(0, 1) + \Delta x \Delta y f(1, 1)$$
di mana $\Delta x = x - \lfloor x \rfloor$ dan $\Delta y = y - \lfloor y \rfloor$.

### 3.2 Polinomial Lagrange
Membangun polinomial derajat $n$ yang melalui seluruh titik tanpa perlu menyelesaikan SPL:
$$P_n(x) = \sum_{i=0}^n y_i L_i(x), \quad L_i(x) = \prod_{j=0, j \neq i}^n \frac{x - x_j}{x_i - x_j}$$

### 3.3 Polinomial Beda Terbagi Newton
Bentuk yang lebih efisien jika ada penambahan titik baru:
$$P_n(x) = f[x_0] + f[x_0, x_1](x - x_0) + f[x_0, x_1, x_2](x - x_0)(x - x_1) + \dots$$
Tabel beda terbagi:
$$f[x_i, x_{i+1}] = \frac{f(x_{i+1}) - f(x_i)}{x_{i+1} - x_i}$$
**Catatan Penting**: Menggunakan polinomial berderajat tinggi ($n > 5$) pada titik yang berjarak sama dapat memicu **Fenomena Runge** (osilasi liar pada ujung interval).

---

## 4. Regresi & Fitting Kurva (Least Squares)
Mencocokkan tren umum dari $m$ titik data $(x_i, y_i)$ di mana $m \gg n$ (jumlah data jauh lebih banyak dari jumlah parameter).

### 4.1 Regresi Linier Sederhana
Meminimalkan jumlah kuadrat galat residu: $S = \sum_{i=1}^m (y_i - (a_0 + a_1 x_i))^2$.
Menurunkan $\frac{\partial S}{\partial a_0} = 0$ dan $\frac{\partial S}{\partial a_1} = 0$ menghasilkan Sistem Persamaan Normal $2 \times 2$:
$$\begin{bmatrix} m & \sum x_i \\ \sum x_i & \sum x_i^2 \end{bmatrix} \begin{bmatrix} a_0 \\ a_1 \end{bmatrix} = \begin{bmatrix} \sum y_i \\ \sum x_i y_i \end{bmatrix}$$

### 4.2 Regresi Polinomial Kuadratik (Orde 2)
Model: $y = a_0 + a_1 x + a_2 x^2$.
Sistem Persamaan Normal $3 \times 3$:
$$\begin{bmatrix} m & \sum x_i & \sum x_i^2 \\ \sum x_i & \sum x_i^2 & \sum x_i^3 \\ \sum x_i^2 & \sum x_i^3 & \sum x_i^4 \end{bmatrix} \begin{bmatrix} a_0 \\ a_1 \\ a_2 \end{bmatrix} = \begin{bmatrix} \sum y_i \\ \sum x_i y_i \\ \sum x_i^2 y_i \end{bmatrix}$$
Sistem ini dapat langsung diselesaikan menggunakan Eliminasi Gauss.

---

## 5. Turunan Numerik
Mengaproksimasi turunan fungsi diskrit menggunakan beda hingga (*finite difference*).

### 5.1 Penurunan Rumus dari Deret Taylor
- **Beda Maju (*Forward Difference*)**:
  $$f'(x) \approx \frac{f(x+h) - f(x)}{h}, \quad \text{Galat: } O(h)$$
- **Beda Mundur (*Backward Difference*)**:
  $$f'(x) \approx \frac{f(x) - f(x-h)}{h}, \quad \text{Galat: } O(h)$$
- **Beda Terpusat (*Central Difference*)**:
  $$f'(x) \approx \frac{f(x+h) - f(x-h)}{2h}, \quad \text{Galat: } O(h^2)$$

Pada pengolahan citra digital, $h = 1$ piksel. Beda terpusat digunakan pada Operator Sobel dan Prewitt karena memiliki akurasi kuadratik $O(h^2)$.

---

## 6. Integrasi Numerik
Menghitung luas daerah di bawah kurva: $I = \int_a^b f(x) \, dx$.

### 6.1 Kaidah Trapezoida (Trapesium Komposit)
Membagi interval $[a, b]$ menjadi $n$ pias dengan lebar $h = \frac{b - a}{n}$:
$$I \approx \frac{h}{2} \left[ f(x_0) + 2 \sum_{i=1}^{n-1} f(x_i) + f(x_n) \right], \quad \text{Galat: } O(h^2)$$

Untuk data dengan interval tidak seragam $\Delta x_i = x_{i+1} - x_i$ (seperti kurva ROC):
$$I \approx \sum_{i=0}^{n-1} \frac{f(x_i) + f(x_{i+1})}{2} \cdot (x_{i+1} - x_i)$$

### 6.2 Kaidah Simpson 1/3 Komposit
Mendekati kurva dengan potongan parabola ($n$ wajib genap):
$$I \approx \frac{h}{3} \left[ f(x_0) + 4 \sum_{i=1, 3, 5}^{n-1} f(x_i) + 2 \sum_{j=2, 4, 6}^{n-2} f(x_j) + f(x_n) \right], \quad \text{Galat: } O(h^4)$$
Menghasilkan ketelitian yang jauh lebih tinggi dibanding trapesium untuk fungsi yang melengkung mulus.

---

## 7. Persamaan Diferensial Biasa (PDB)
Menyelesaikan masalah nilai awal (*Initial Value Problem*): $\frac{dy}{dt} = f(t, y), \quad y(t_0) = y_0$.

### 7.1 Metode Euler
$$y_{n+1} = y_n + h \cdot f(t_n, y_n), \quad \text{Galat Global: } O(h)$$

### 7.2 Metode Heun (Euler Terbessarkan / RK2)
Skema Prediktor-Korektor:
$$y_{n+1}^* = y_n + h \cdot f(t_n, y_n) \quad \text{(Prediktor)}$$
$$y_{n+1} = y_n + \frac{h}{2} [f(t_n, y_n) + f(t_{n+1}, y_{n+1}^*)] \quad \text{(Korektor)}, \quad \text{Galat Global: } O(h^2)$$

### 7.3 Metode Runge-Kutta Orde 4 (RK4)
Mengevaluasi 4 nilai kemiringan lereng:
$$k_1 = f(t_n, y_n)$$
$$k_2 = f\left(t_n + \frac{h}{2}, y_n + \frac{h}{2} k_1\right)$$
$$k_3 = f\left(t_n + \frac{h}{2}, y_n + \frac{h}{2} k_2\right)$$
$$k_4 = f(t_n + h, y_n + h k_3)$$
$$y_{n+1} = y_n + \frac{h}{6} (k_1 + 2k_2 + 2k_3 + k_4), \quad \text{Galat Global: } O(h^4)$$
Metode standar industri untuk simulasi fisika karena akurasi dan kestabilannya yang luar biasa tinggi.
