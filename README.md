# Pipeline Pengolahan Data — Tugas Besar Probabilitas dan Statistika

Repositori ini berisi kode Python yang digunakan untuk mengolah data **Screen Time vs Mental Wellness**, mulai dari penyaringan (*filtering*) rentang usia, pengambilan sampel acak (*simple random sampling*), pembuatan tabel dalam berbagai format (`.csv`, `.md`, `.docx`), perhitungan statistik deskriptif, inferensial, dan regresi menggunakan `numpy`, `pandas`, dan `scipy`, hingga pembuatan grafik visualisasi dengan `matplotlib`.

## Alur Pipeline

1. **Penyaringan & Pengambilan Sampel (`src/filter_dan_sampel.py`)**
   - Membaca dataset mentah `data/raw/ScreenTime vs MentalWellness.csv` (`400` baris, `U0001`–`U0400`) dengan `pandas`.
   - Menyaring responden pada rentang usia **18–30 tahun** (inklusif) menghasilkan **198 baris** (`data/processed/data_usia_18_30.csv`).
   - Mengambil **100 sampel acak** (`random.Random(42).sample(...)`) lalu mengurutkannya berdasarkan `user_id` (`U0005`–`U0396`) menjadi `data/processed/sampel_100_usia_18_30.csv`.

2. **Pembuatan Tabel (`src/buat_tabel.py`)**
   - Memetakan kolom menjadi tabel siap laporan (`ID`, `Usia`, `Gender`, `Screen Time per Hari (X) (jam)`, `Durasi Tidur per Hari (Y) (jam)`).
   - Menghasilkan 3 format sekaligus di `outputs/tabel/`:
     - `tabel_sampel_100.csv`
     - `tabel_sampel_100.md`
     - `Tabel_ScreenTime_Tidur_Usia18-30.docx`

3. **Analisis Statistik (`src/analisis_statistik.py`)**
   - Menghitung statistik deskriptif dengan `numpy` untuk Screen Time ($X$) dan Durasi Tidur ($Y$), termasuk $\sum X, \sum Y, \sum X^2, \sum Y^2, \sum XY, S_{xx}, S_{yy}, S_{xy}$.
   - Menghitung Interval Kepercayaan **90%** dan **95%** untuk rata-rata $\mu_Y$ (distribusi $t$, $df = 99$) dan variansi $\sigma_Y^2$ (distribusi $\chi^2$, $df = 99$) menggunakan `scipy.stats`.
   - Menjalankan uji hipotesis rata-rata satu arah dan dua arah ($\mu_0 \in \{6{,}5;\ 6{,}8;\ 7{,}0;\ 7{,}5\}$).
   - Menjalankan uji $F$ perbandingan variansi durasi tidur antara kelompok *screen time* rendah ($\le$ median $X$) dan tinggi ($>$ median $X$).
   - Menghitung korelasi Pearson ($r$), koefisien determinasi ($R^2$), serta regresi linier sederhana ($\hat{Y} = a + bX$).
   - Menyimpan ringkasan ke `outputs/ringkasan_statistik.txt`.

4. **Pembuatan Grafik (`src/buat_grafik.py`)**
   - Merender 7 grafik PNG menggunakan `matplotlib` ke `outputs/grafik/`:
     - `chart_21_histogram.png` — Histogram ganda distribusi Screen Time ($X$) dan Durasi Tidur ($Y$)
     - `chart_312_t_90.png` & `chart_312_t_95.png` — Kurva distribusi $t$ ($df=99$) interval kepercayaan 90% & 95%
     - `chart_312_chi2_90.png` & `chart_312_chi2_95.png` — Kurva distribusi $\chi^2$ ($df=99$) interval kepercayaan 90% & 95%
     - `chart_34_f_dist.png` — Kurva distribusi $F(49, 49)$ untuk uji perbandingan variansi
     - `chart_35_scatter.png` — Scatter plot Screen Time vs Durasi Tidur beserta garis regresi linier

## Struktur Direktori

```text
tubes_probstat/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── ScreenTime vs MentalWellness.csv
│   └── processed/
│       ├── data_usia_18_30.csv
│       └── sampel_100_usia_18_30.csv
├── src/
│   ├── __init__.py
│   ├── filter_dan_sampel.py
│   ├── buat_tabel.py
│   ├── analisis_statistik.py
│   └── buat_grafik.py
└── outputs/
    ├── tabel/
    │   ├── tabel_sampel_100.csv
    │   ├── tabel_sampel_100.md
    │   └── Tabel_ScreenTime_Tidur_Usia18-30.docx
    ├── grafik/
    │   ├── chart_21_histogram.png
    │   ├── chart_312_t_90.png
    │   ├── chart_312_t_95.png
    │   ├── chart_312_chi2_90.png
    │   ├── chart_312_chi2_95.png
    │   ├── chart_34_f_dist.png
    │   └── chart_35_scatter.png
    └── ringkasan_statistik.txt
```

## Cara Menjalankan

### 1. Persiapan Lingkungan

Jika dijalankan secara lokal, pasang dependensi (di Google Colab, seluruh pustaka ini sudah tersedia secara bawaan):

```powershell
pip install -r requirements.txt
```

### 2. Jalankan Skrip Secara Berurutan

```powershell
python src/filter_dan_sampel.py --umur-min 18 --umur-maks 30 --jumlah-sampel 100 --seed 42
python src/buat_tabel.py
python src/analisis_statistik.py
python src/buat_grafik.py
```
