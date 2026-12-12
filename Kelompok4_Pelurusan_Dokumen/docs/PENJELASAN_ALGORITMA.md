# Dari Rumus Matematika ke Algoritma dan Kode

Dokumen ini menjelaskan **bagian inti** program (Eliminasi Gauss, Dekomposisi LU, dan penyusunan SPL homografi)
dengan satu pola yang sama di setiap bagian:

> **rumus matematika → langkah algoritma (pseudo-code) → baris kode → contoh angka**

Semua angka pada contoh dihitung oleh kode proyek ini sendiri (bukan angka karangan), sehingga dapat
diperiksa ulang di tab **“Rincian SPL”** halaman web (`python web/server.py`).

## 0. Peta singkat

| Tahap | Rumus kunci | Fungsi (berkas) |
|---|---|---|
| 1. Model foto miring | $x=\dfrac{h_{11}u+h_{12}v+h_{13}}{h_{31}u+h_{32}v+1}$ | — (model) |
| 2. Linearisasi → SPL $A\mathbf h=\mathbf b$ | cross-multiplication dengan penyebut | `build_system` (`homography.py`) |
| 3a. Eliminasi Gauss | $a_{ij}\leftarrow a_{ij}-m_{ik}a_{kj}$, $m_{ik}=a_{ik}/a_{kk}$ | `gauss_eliminate` (`linsolve.py`) |
| 3b. Back substitution | $x_i=\bigl(c_i-\sum_{j>i}u_{ij}x_j\bigr)/u_{ii}$ | `back_substitution` |
| 3c. Dekomposisi LU | $PA=LU$, $L_{ik}=m_{ik}$ | `lu_decompose`, `lu_solve` |
| 4. Normalisasi (opsional) | $H=T_p^{-1}H'T_t$ | `_similarity_normalizer`, `solve_homography` |
| 5. Inverse warping | $(x,y)=H(u,v)$, bilinear | `inverse_warp`, `sample_bilinear` (`warp.py`) |
| 6. Pengukuran mutu SPL | $\kappa_1(A)=\lVert A\rVert_1\lVert A^{-1}\rVert_1$, $\lVert A\mathbf h-\mathbf b\rVert_2$ | `cond1`, `residual_norm` |

Notasi: $(u,v)$ = koordinat pada **citra hasil** (dokumen tegak, bidang datar), $(x,y)$ = koordinat pada **foto miring**.
$H$ memetakan $(u,v)\to(x,y)$ — arah “hasil → foto” sengaja dipilih agar langsung dipakai untuk *inverse warping* (bagian 5).

---

## 1. Dari foto miring ke Sistem Persamaan Linier

### 1.1 Rumus
Kamera pinhole memotret bidang datar (kertas). Hubungan titik kertas dan titik foto adalah **homografi**
(transformasi proyektif) yang ditulis dengan koordinat homogen:

$$
\begin{bmatrix} q_1\\ q_2\\ q_3\end{bmatrix}=
\begin{bmatrix} h_{11}&h_{12}&h_{13}\\ h_{21}&h_{22}&h_{23}\\ h_{31}&h_{32}&1\end{bmatrix}
\begin{bmatrix} u\\ v\\ 1\end{bmatrix},\qquad
x=\frac{q_1}{q_3},\quad y=\frac{q_2}{q_3}
$$

$H$ hanya punya **8 bilangan tak diketahui**: 9 elemen dikurangi 1 derajat kebebasan skala (dibakukan $h_{33}=1$).
Setiap pasang titik $(u,v)\leftrightarrow(x,y)$ memberi 2 persamaan, maka **4 sudut kertas = 8 persamaan = SPL 8×8**.

### 1.2 Mengapa ini SPL (linearisasi)
Persamaan di atas **tidak linier** dalam $h$ karena ada pembagian. Lakukan cross-multiplication dengan penyebut:

$$
x\,(h_{31}u+h_{32}v+1)=h_{11}u+h_{12}v+h_{13}
\;\Longrightarrow\;
\boxed{h_{11}u+h_{12}v+h_{13}-h_{31}\,(ux)-h_{32}\,(vx)=x}
$$
$$
y\,(h_{31}u+h_{32}v+1)=h_{21}u+h_{22}v+h_{23}
\;\Longrightarrow\;
\boxed{h_{21}u+h_{22}v+h_{23}-h_{31}\,(uy)-h_{32}\,(vy)=y}
$$

Di sini $u,v,x,y$ adalah **angka yang diketahui** (koordinat sudut), yang tidak diketahui hanya $h_{ij}$ dan semuanya
berpangkat satu — jadi persamaannya linier. Tiap persamaan menjadi **satu baris** matriks $A$, ruas kanannya satu elemen $\mathbf b$:

$$
\underbrace{\begin{bmatrix}
u_i&v_i&1&0&0&0&-u_ix_i&-v_ix_i\\
0&0&0&u_i&v_i&1&-u_iy_i&-v_iy_i
\end{bmatrix}}_{\text{2 baris untuk titik ke-}i}
\begin{bmatrix}h_{11}\\h_{12}\\h_{13}\\h_{21}\\h_{22}\\h_{23}\\h_{31}\\h_{32}\end{bmatrix}
=\begin{bmatrix}x_i\\y_i\end{bmatrix}
$$

Ditumpuk untuk $i=1..4$ → $A\mathbf h=\mathbf b$ dengan $A\in\mathbb R^{8\times8}$.

### 1.3 Algoritma → kode (`build_system`)
```
untuk i = 1..4:                       # tiap sudut
    (u, v) = sudut ke-i pada citra hasil ;  (x, y) = pasangannya pada foto
    baris 2i-1 :  A = [u v 1 0 0 0 -u*x -v*x],  b = x
    baris 2i   :  A = [0 0 0 u v 1 -u*y -v*y],  b = y
```
```python
for i in range(4):
    u, v = T[i]; x, y = P[i]
    A[2*i]   = [u, v, 1, 0, 0, 0, -u*x, -v*x];  b[2*i]   = x
    A[2*i+1] = [0, 0, 0, u, v, 1, -u*y, -v*y];  b[2*i+1] = y
```
Satu baris kode = satu rumus kotak di atas; tidak ada langkah tersembunyi.

### 1.4 Contoh angka
Citra hasil 100×100, sudutnya $(0,0),(100,0),(100,100),(0,100)$; pada foto sudut itu berada di
$(10,20),(90,10),(80,95),(15,85)$. Hasil `build_system`:

```
A (8x8)                                          b
[   0    0   1    0    0   0     -0     -0 ]    10    <- titik 1, persamaan-x  (u=0, v=0)
[   0    0   0    0    0   1     -0     -0 ]    20    <- titik 1, persamaan-y
[ 100    0   1    0    0   0  -9000     -0 ]    90    <- titik 2: u=100, x=90 -> -u*x = -9000
[   0    0   0  100    0   1  -1000     -0 ]    10
[ 100  100   1    0    0   0  -8000  -8000 ]    80
[   0    0   0  100  100   1  -9500  -9500 ]    95
[   0  100   1    0    0   0     -0  -1500 ]    15
[   0    0   0    0  100   1     -0  -8500 ]    85
```
Solusinya $H=\begin{bmatrix}0{,}568&0{,}0787&10\\-0{,}1258&0{,}8124&20\\-0{,}002578&0{,}001911&1\end{bmatrix}$.
Pemeriksaan: $H(0,0)=(10,20)$, $H(100,100)=(80,95)$ — keempat sudut kembali tepat.

---

## 2. Eliminasi Gauss

### 2.1 Rumus
Tujuan: mengubah $A\mathbf x=\mathbf b$ menjadi $U\mathbf x=\mathbf c$ dengan $U$ **segitiga atas** (nol di bawah diagonal)
lewat operasi baris yang tidak mengubah solusi. Pada tahap $k$ (kolom ke-$k$ dinolkan di bawah diagonal):

$$
m_{ik}=\frac{a^{(k)}_{ik}}{a^{(k)}_{kk}},\qquad
a^{(k+1)}_{ij}=a^{(k)}_{ij}-m_{ik}\,a^{(k)}_{kj},\qquad
b^{(k+1)}_i=b^{(k)}_i-m_{ik}\,b^{(k)}_k,\qquad i=k+1,\dots,n
$$

Cek: untuk $j=k$, $a^{(k+1)}_{ik}=a_{ik}-\frac{a_{ik}}{a_{kk}}a_{kk}=0$ ✔.

### 2.2 Pivoting
Rumus di atas **membagi dengan $a_{kk}$**. Jika $a_{kk}=0$ pembagian gagal; jika kecil, $m_{ik}$ besar dan galat pembulatan membengkak.
*Partial pivoting*: sebelum eliminasi tahap $k$, pilih baris $p$ dengan elemen terbesar di kolom itu lalu tukar:

$$
p=\arg\max_{i\ge k}\,|a^{(k)}_{ik}|,\qquad \text{tukar baris }k\leftrightarrow p
\quad\Rightarrow\quad |m_{ik}|\le 1\ \text{untuk semua } i
$$

**Pada SPL homografi, pivoting bukan kosmetik.** Lihat contoh 1.4: sudut pertama $(u,v)=(0,0)$ membuat $a_{00}=0$,
sehingga Gauss naif berhenti di tahap pertama (`SingularMatrixError: pivot ke-0 = 0`), padahal SPL-nya punya solusi unik.
Dengan pivoting urutan baris dipilih ulang `[2,4,0,3,5,1,7,6]` dan SPL selesai dengan residual $2{,}5\times10^{-15}$.

### 2.3 Back substitution
Setelah $U\mathbf x=\mathbf c$, baris terakhir hanya memuat $x_n$; naik satu baris, hanya satu bilangan baru:

$$
x_n=\frac{c_n}{u_{nn}},\qquad
x_i=\frac{1}{u_{ii}}\Bigl(c_i-\sum_{j=i+1}^{n}u_{ij}x_j\Bigr),\quad i=n-1,\dots,1
$$

### 2.4 Algoritma → kode (`gauss_eliminate`, `back_substitution`)

| Pseudo-code | Kode (`rektifikasi/linsolve.py`) |
|---|---|
| untuk $k=0..n-2$ | `for k in range(n - 1):` |
| $p=\arg\max_{i\ge k}\lvert a_{ik}\rvert$ | `p = k + int(np.argmax(np.abs(A[k:, k])))` |
| tukar baris $k\leftrightarrow p$ (juga $b$) | `A[[k, p]] = A[[p, k]]` ; `b[[k, p]] = b[[p, k]]` |
| jika pivot ≈ 0 → singular | `if abs(A[k, k]) <= thr: raise SingularMatrixError(...)` |
| untuk $i=k+1..n-1$ | `for i in range(k + 1, n):` |
| $m_{ik}=a_{ik}/a_{kk}$ | `m = A[i, k] / A[k, k]` |
| $a_{ij}\leftarrow a_{ij}-m\,a_{kj}$ untuk $j=k..n-1$ | `A[i, k:] -= m * A[k, k:]` (satu operasi vektor) |
| $b_i\leftarrow b_i-m\,b_k$ | `b[i] -= m * b[k]` |
| (pastikan $a_{ik}=0$ persis) | `A[i, k] = 0.0` |
| untuk $i=n-1..0$ ; $x_i=(c_i-\sum u_{ij}x_j)/u_{ii}$ | `for i in range(n-1, -1, -1): s = y[i] - np.dot(U[i, i+1:], x[i+1:]); x[i] = s / U[i, i]` |

Threshold singular bersifat **relatif**: `thr = tol * max|A|` (bawaan `tol = 1e-12`), sebab nilai absolut pivot bergantung pada satuan koordinat.

### 2.5 Contoh angka 3×3 (bisa dilacak dengan tangan)
$$
\begin{bmatrix}2&1&1\\4&3&3\\8&7&9\end{bmatrix}\mathbf x=\begin{bmatrix}4\\10\\24\end{bmatrix}
$$
* **Tahap 0.** Kolom 0: $|2|,|4|,|8|$ → pivot 8 (baris 2), tukar baris 0↔2. Multiplier: $m=4/8=0{,}5$ dan $2/8=0{,}25$.
  Baris dua menjadi $[0,\,-0{,}5,\,-1{,}5\mid-2]$ dan baris tiga $[0,\,-0{,}75,\,-1{,}25\mid-2]$.
* **Tahap 1.** Kolom 1: $|-0{,}5|<|-0{,}75|$ → tukar. Multiplier $m=0{,}5/0{,}75=0{,}6667$; elemen terakhir $-1{,}5-0{,}6667(-1{,}25)=-0{,}6667$.
* $U=\begin{bmatrix}8&7&9\\0&-0{,}75&-1{,}25\\0&0&-0{,}6667\end{bmatrix},\ \mathbf c=\begin{bmatrix}24\\-2\\-0{,}6667\end{bmatrix}$.
* Back substitution: $x_3=1$; $x_2=(-2+1{,}25)/(-0{,}75)=1$; $x_1=(24-7-9)/8=1$. Cocok dengan $(1,1,1)$ ✔.

Biaya: $\approx\tfrac23n^3$ operasi untuk eliminasi dan $n^2$ untuk back substitution.

---

## 3. Dekomposisi LU

### 3.1 Rumus: LU adalah “rekaman” eliminasi Gauss
Satu tahap eliminasi sama dengan mengalikan dari kiri dengan matriks elementer
$M_k=I-\mathbf m_k\mathbf e_k^{\!\top}$, dengan $\mathbf m_k=(0,\dots,0,m_{k+1,k},\dots,m_{n,k})^{\!\top}$:

$$
M_{n-1}\cdots M_2M_1A=U
\;\Longrightarrow\;
A=\underbrace{M_1^{-1}M_2^{-1}\cdots M_{n-1}^{-1}}_{L}\,U
$$

Invers $M_k$ hanya membalik tanda: $M_k^{-1}=I+\mathbf m_k\mathbf e_k^{\!\top}$. Karena $\mathbf e_k^{\!\top}\mathbf m_j=0$ untuk $k\le j$,
hasil kali inversnya **tidak saling mengganggu** dan hanya menumpuk semua multiplier:

$$
L=I+\sum_k\mathbf m_k\mathbf e_k^{\!\top}
\;\Longrightarrow\;
L_{ii}=1,\qquad L_{ik}=m_{ik}\ (i>k),\qquad L_{ij}=0\ (j>i)
$$

Artinya **tidak ada hitungan tambahan**: algoritma LU = algoritma Gauss + menyimpan $m_{ik}$ di $L$.
Dengan pivoting: $PA=LU$ dengan $P$ matriks permutasi (disimpan sebagai vektor `perm`, sehingga `A[perm] = L @ U`).

### 3.2 Menyelesaikan SPL dengan LU
$A\mathbf x=\mathbf b\Rightarrow PA\mathbf x=P\mathbf b\Rightarrow L(U\mathbf x)=P\mathbf b$. Misalkan $\mathbf y=U\mathbf x$:

$$
L\mathbf y=P\mathbf b\ \ \text{(forward substitution)}:\quad y_i=b_{\pi(i)}-\sum_{j<i}L_{ij}y_j
\qquad\qquad
U\mathbf x=\mathbf y\ \ \text{(back substitution, bagian 2.3)}
$$

Forward dan back substitution masing-masing hanya $n^2$ operasi. Itulah **keunggulan LU**: faktorisasi ($\tfrac23n^3$) dikerjakan **sekali**,
setiap ruas kanan baru cukup $2n^2$. Untuk invers (dipakai menghitung $\kappa$) LU ±2,7× (n=8) hingga ±16,7× (n=64) lebih hemat daripada mengulang Gauss.
Untuk **satu** SPL per foto, LU setara Gauss — dan waktu SPL (≈1 ms) jauh lebih kecil daripada waktu warping (≈0,4 s).

### 3.3 Algoritma → kode (`lu_decompose`, `lu_solve`)

| Pseudo-code | Kode |
|---|---|
| $L\leftarrow I$, $U\leftarrow A$, `perm = [0..n-1]` | `L = np.eye(n)`; `U = A.copy()`; `perm = np.arange(n)` |
| pilih pivot $p$, tukar baris $k\leftrightarrow p$ pada $U$ dan `perm` | `U[[k,p]] = U[[p,k]]` ; `perm[[k,p]] = perm[[p,k]]` |
| **tukar multiplier yang sudah tersimpan** (kolom $0..k-1$) | `L[[k,p], :k] = L[[p,k], :k]` |
| $m_{ik}=u_{ik}/u_{kk}$ | `m = U[i, k] / U[k, k]` |
| **simpan multiplier:** $L_{ik}=m_{ik}$ | `L[i, k] = m` |
| $u_{ij}\leftarrow u_{ij}-m\,u_{kj}$ | `U[i, k:] -= m * U[k, k:]` |
| $\mathbf y=L^{-1}(P\mathbf b)$ | `pb = b[perm]` ; `forward_substitution(L, pb)` |
| $\mathbf x=U^{-1}\mathbf y$ | `back_substitution(U, y)` |

Baris “tukar multiplier” sering terlupa: jika baris $k$ dan $p$ ditukar tetapi multiplier lama tidak ikut ditukar,
$L$ tidak lagi cocok dengan $U$ dan $PA\neq LU$. Unit test `test_lu_factorisation_and_solve` memeriksa $PA=LU$ langsung.

### 3.4 Contoh angka (matriks 3×3 yang sama dengan 2.5)
`lu_decompose` menghasilkan `perm = [2, 0, 1]` dan

$$
L=\begin{bmatrix}1&0&0\\0{,}25&1&0\\0{,}5&0{,}6667&1\end{bmatrix},\qquad
U=\begin{bmatrix}8&7&9\\0&-0{,}75&-1{,}25\\0&0&-0{,}6667\end{bmatrix}
$$

$U$ **identik** dengan hasil Gauss (2.5) dan isi $L$ = multiplier yang dipakai di sana (0,25 dan 0,5 dari tahap 0; 0,6667 dari tahap 1).
$PA$ = baris A urutan `[2,0,1]` = $\begin{bmatrix}8&7&9\\2&1&1\\4&3&3\end{bmatrix}=LU$ ✔. Forward/back substitution: $L\mathbf y=P\mathbf b=(24,4,10)\Rightarrow \mathbf y=(24,-2,-0{,}6667)$,
lalu $U\mathbf x=\mathbf y\Rightarrow \mathbf x=(1,1,1)$.

---

## 4. Normalisasi koordinat (Hartley) — opsional

Kolom $A$ bercampur orde: $1$, $u,v\sim10^3$, dan $ux,vx\sim10^6$. Matriks seperti ini **berkondisi buruk** ($\kappa_1(A)\approx10^6$–$10^7$ pada foto asli).
Perbaikan: pindahkan dan skalakan kedua himpunan titik terlebih dahulu.

$$
\mathbf c=\text{rerata titik},\quad d=\text{rerata }\lVert\mathbf p_i-\mathbf c\rVert,\quad s=\frac{\sqrt2}{d},\qquad
T=\begin{bmatrix}s&0&-s c_x\\0&s&-s c_y\\0&0&1\end{bmatrix}
$$

Langkah: $u'=T_tu$ dan $x'=T_px$ → susun & selesaikan SPL → $H'$ → **kembalikan** ke piksel dengan
$H=T_p^{-1}H'T_t$ lalu bagi $H_{33}$ agar $h_{33}=1$ lagi (kode: `solve_homography(..., normalize=True)`).
Hasil pengukuran: $\kappa_1(A)$ turun dari ≈$6\times10^6$ menjadi ≈13. Pada float64 akurasi hasil akhir tidak berubah (galat didominasi ketelitian sudut),
tetapi normalisasi melindungi pada float32 dan data yang lebih buruk.

---

## 5. Inverse warping dan interpolasi bilinear

### 5.1 Mengapa *inverse* (hasil → foto)
Memetakan foto → hasil meninggalkan **lubang** (beberapa piksel hasil tak pernah terkena). Karena $H$ sudah memetakan $(u,v)\to(x,y)$,
kita lakukan sebaliknya dari sudut pandang hasil: untuk **setiap piksel hasil** $(u,v)$ tanyakan “warnanya diambil dari foto di mana?”.
Setiap piksel hasil pasti terisi.

### 5.2 Rumus
$$
\begin{bmatrix}q_1\\q_2\\q_3\end{bmatrix}=H\begin{bmatrix}u\\v\\1\end{bmatrix},\quad
x=\frac{q_1}{q_3},\ y=\frac{q_2}{q_3}
$$
$(x,y)$ umumnya **bukan bilangan bulat**, jadi nilainya diinterpolasi dari 4 piksel tetangga. Dengan $x_0=\lfloor x\rfloor$, $y_0=\lfloor y\rfloor$,
$\alpha=x-x_0$, $\beta=y-y_0$:

$$
f(x,y)=(1-\alpha)(1-\beta)f_{00}+\alpha(1-\beta)f_{10}+(1-\alpha)\beta f_{01}+\alpha\beta f_{11}
$$

Keempat bobot bernilai 0–1 dan berjumlah 1 (rata-rata berbobot jarak). *Nearest* hanya mengambil piksel terdekat (`np.rint`) — lebih cepat, tetapi bergerigi.

### 5.3 Algoritma → kode (`inverse_warp`, `sample_bilinear`)
```
untuk setiap (u, v) pada grid citra hasil:
    q = H · [u, v, 1] ;  x = q1/q3 ;  y = q2/q3
    jika (x, y) di luar foto: piksel = warna isian
    selain itu: piksel = bilinear(foto, x, y)
```
```python
u, v = np.meshgrid(np.arange(out_w), np.arange(out_h))          # seluruh piksel hasil sekaligus
den = H[2,0]*u + H[2,1]*v + H[2,2]                              # q3
x = (H[0,0]*u + H[0,1]*v + H[0,2]) / den                        # q1/q3
y = (H[1,0]*u + H[1,1]*v + H[1,2]) / den                        # q2/q3
a = xs - x0;  b = ys - y0                                       # alpha, beta
out = (1-a)*(1-b)*f00 + a*(1-b)*f10 + (1-a)*b*f01 + a*b*f11    # rumus bilinear
```

---

## 6. Mengukur mutu penyelesaian SPL

* **Residual** $\lVert A\mathbf h-\mathbf b\rVert_2$: seberapa tepat $\mathbf h$ memenuhi persamaan (≈$10^{-15}$ = ketelitian mesin). Kode: `residual_norm`.
* **Condition number** $\kappa_1(A)=\lVert A\rVert_1\lVert A^{-1}\rVert_1$, $\ \lVert M\rVert_1=\max_j\sum_i|m_{ij}|$ (jumlah kolom absolut terbesar).
  Galat relatif solusi ≲ $\kappa\cdot\varepsilon_{\text{mesin}}$ — makin besar $\kappa$, makin peka SPL terhadap pembulatan.
  $A^{-1}$ dihitung tanpa pustaka: kolom ke-$j$ adalah solusi $A\mathbf z=\mathbf e_j$ → **satu LU + $n$ kali forward/back substitution** (`invert_lu`).
* **Validasi silang** (hanya di `tests/` dan `scripts/`, tidak di modul inti): hasil dibandingkan dengan `numpy.linalg.solve`,
  `cv2.getPerspectiveTransform`, dan aritmetika pecahan eksak (`fractions.Fraction`, `exact.py`).

## 7. Alur ujung ke ujung
```
foto ──► 4 sudut (otomatis / manual) ──► validate_corners (tidak boleh 3 titik segaris)
     ──► build_system  (rumus 1.2)         ──► A, b
     ──► lu_decompose + lu_solve   atau   gauss_solve  (bagian 2–3)  ──► h ──► H
     ──► inverse_warp  (bagian 5)          ──► citra hasil tegak
```
Sumber galat dominan bukan aritmetika SPL melainkan **ketelitian sudut**: galat sudut diteruskan ≈1:1 ke seluruh dokumen (eksperimen E4), sehingga
penentuan sudut yang teliti lebih penting daripada memilih Gauss atau LU.
