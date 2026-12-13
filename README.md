# Optimasi Alokasi Anggaran Pemasaran Digital (Simpleks, Dualitas & Analisis Sensitivitas)

Proyek Pemrograman Linear untuk mengoptimalkan alokasi anggaran pemasaran digital sebesar **USD 100.000** pada 6 kanal iklan menggunakan **Two-Phase Simplex (*from scratch*)**, verifikasi **SciPy HiGHS**, **Teorema Dualitas (*Shadow Price*)**, **Analisis Sensitivitas**, serta **Dasbor Interaktif Gradio** (termasuk **Front Pareto**).

- **Mata Kuliah:** Teknik Optimasi — S1 Sains Data, FMIPA UNESA
- **Dataset:** *Marketing Campaign Performance Dataset* (`manishabhatt22/marketing-campaign-performance-dataset` via `kagglehub`, 200.000 kampanye tahun 2021)

## Ringkasan Hasil Utama

| Indikator | Strategi Awal (Merata) | Strategi Optimal Simpleks | Perubahan |
| :--- | :---: | :---: | :---: |
| Total Anggaran | USD 100.000 | USD 100.000 | Tetap |
| Estimasi Total Konversi | 406,81 | **408,19** | **+1,38 (+0,34%)** |
| Estimasi Total Impresi | 50.884 | **50.856** | Aman (target minimal 48.340) |

**Alokasi Optimal per Kanal:** Website **USD 35.000 (35%)**, Email **USD 35.000 (35%)**, Facebook **USD 15.000 (15%)**, Instagram **USD 5.000 (5%)**, YouTube **USD 5.000 (5%)**, Google Ads **USD 5.000 (5%)**.

## Fitur Dasbor Interaktif (`app.py`)

Dasbor berbasis **Gradio** mengemas solver *Two-Phase Simplex* & SciPy HiGHS untuk demo langsung saat presentasi UAS dengan 5 *slider* interaktif (`B_total`, `L_i`, `U_i`, `V_min %`, dan simulasi perubahan performa Facebook `%`):

1. **Tab 1 — Alokasi & Shadow Price:** Grafik perbandingan alokasi *Baseline* vs Optimal, bukti Dualitas Kuat ($Z^* = W^*$), tabel Primal, dan tabel *Shadow Price*.
2. **Tab 2 — Konvergensi Simpleks:** Visualisasi lintasan iterasi Fase I (Kelayakan) → Fase II (Optimalitas) beserta riwayat pivotnya.
3. **Tab 3 — Front Pareto:** Kurva *trade-off* maksimasi Konversi ($Z$) vs Impresi ($V$) dengan metode $\epsilon$-constraint, memperlihatkan posisi solusi aktif dan strategi *baseline* yang terdominasi.
4. **Tab 4 — Sensitivitas Live:** Kurva sensitivitas total anggaran ($\pm 30\%$) dengan *shadow price* dinamis serta tabel toleransi perubahan koefisien $r_i$.


## Alur Notebook

1. **Setup Lingkungan** — impor pustaka & folder keluaran.
2. **Akuisisi & Pra-Pemrosesan** — unduh otomatis via `kagglehub`, pembersihan biaya & tanggal, fitur rasio per dolar (`Conv_per_Dollar`, `Impr_per_Dollar`).
3. **Exploratory Data Analysis (EDA)** — audit kualitas, keseimbangan kategorikal, deskriptif & *skewness*, *outlier* IQR, korelasi, parameter empiris kanal ($r_i, v_i$), pivot lintas tipe kampanye, stabilitas bulanan, dan visualisasi ringkas.
4. **Model Matematis & Baseline** — formulasi Primal, bentuk standar Simpleks, acuan alokasi merata, dan matriks kendala.
5. **Solusi Primal** — *Two-Phase Simplex* dari awal + verifikasi silang `scipy.optimize.linprog (highs)`, status *slack/surplus*, dan log iterasi.
6. **Dualitas & Shadow Price** — pembuktian *Strong Duality* ($Z^* = W^*$), *Complementary Slackness*, dan interpretasi manajerial.
7. **Analisis Sensitivitas** — rentang validitas RHS, simulasi anggaran `-30%` s.d. `+30%` (*breakpoints* di USD 90k & USD 120k), dan toleransi koefisien $r_i$.
8. **Visualisasi & Ekspor** — 4 grafik 300 DPI + ekspor 8 tabel CSV dan 1 Excel multi-sheet ke `outputs/`.
9. **Ringkasan Eksekutif** — empat rekomendasi keputusan bisnis.

## Struktur Folder

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── app.py                                 # Dasbor interaktif Gradio (Nilai Tambah UAS)
├── marketing_budget_simplex_optimization.ipynb  # Notebook utama dari Google Colab
└── outputs/                               # Grafik 300 DPI (.png), tabel (.csv), dan Excel (.xlsx)
```

## Cara Menjalankan

### 1. Notebook Eksperimen
- **Google Colab:** Buka file `.ipynb`, lalu pilih **Runtime -> Run all** (dataset diunduh otomatis via `kagglehub`).
- **Lokal:** Jalankan `pip install -r requirements.txt`, lalu ubah `OUTPUT_DIR = "/content/outputs"` pada Cell 1 menjadi `"./outputs"`.

### 2. Dasbor Interaktif Gradio
- **Lokal (terminal):**
  ```bash
  pip install -r requirements.txt
  python app.py
  ```
- **Langsung dari Google Colab (mendapat tautan publik sementara):**
  ```bash
  !python /content/app.py --share
  ```
