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

## Ringkasan Dampak Utama

| Indikator Kinerja | Strategi Awal (Bagi Rata) | Strategi Optimal (Disarankan) | Dampak Perubahan |
| :--- | :---: | :---: | :---: |
| **Total Anggaran Kampanye** | USD 100,000 | USD 100,000 | Tetap (Tanpa Tambahan Biaya) |
| **Estimasi Total Konversi** | 406.81 konversi | 408.19 konversi | **+1.38 konversi (+0.34%)** |
| **Estimasi Total Impresi** | 50,884 impresi | 50,856 impresi | **Aman (+2,515 di atas target 48,340)** |

---

### Keputusan 1: Pembagian Anggaran per Kanal Pemasaran

Hentikan pembagian anggaran merata (USD 16,667 per kanal) dan pusatkan **70% anggaran** pada dua kanal dengan efisiensi konversi tertinggi (**Website** dan **Email**), sementara tiga kanal terendah dijaga pada batas minimal.

| Kanal Pemasaran | Anggaran Awal | Rekomendasi Anggaran | Perubahan Dana | Porsi | Estimasi Konversi | Arahan Eksekusi |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Website** | USD 16,667 | **USD 35,000** | +USD 18,333 | 35% | 143.68 | Naikkan ke batas maksimal |
| **Email** | USD 16,667 | **USD 35,000** | +USD 18,333 | 35% | 142.74 | Naikkan ke batas maksimal |
| **Facebook** | USD 16,667 | **USD 15,000** | -USD 1,667 | 15% | 60.96 | Jadikan kanal penyeimbang |
| **Instagram** | USD 16,667 | **USD 5,000** | -USD 11,667 | 5% | 20.31 | Turunkan ke batas minimal |
| **YouTube** | USD 16,667 | **USD 5,000** | -USD 11,667 | 5% | 20.27 | Turunkan ke batas minimal |
| **Google Ads** | USD 16,667 | **USD 5,000** | -USD 11,667 | 5% | 20.23 | Turunkan ke batas minimal |
| **TOTAL** | **USD 100,000** | **USD 100,000** | **USD 0** | **100%** | **408.19** | **Efisiensi maksimal dalam batas aman** |

---

### Keputusan 2: Prioritas Investasi & Perubahan Kebijakan Internal

Apabila manajemen mempertimbangkan penambahan dana atau penyesuaian aturan batas anggaran, berikut urutan kebijakan dengan dampak terbesar per perubahan **USD 1,000**:

| Urutan | Opsi Kebijakan Perusahaan | Dampak Konversi (per USD 1,000) | Rentang Berlaku | Rekomendasi untuk Pimpinan |
| :---: | :--- | :---: | :---: | :--- |
| **1** | **Menambah Total Anggaran Kampanye** | **+4.064 konversi** | USD 95,053 – USD 120,000 | **Prioritas Utama.** Layak disetujui bila nilai keuntungan per pelanggan di atas USD 246.05. |
| **2** | **Menaikkan Batas Maksimal Website** | **+0.041 konversi** | USD 15,000 – USD 45,000 | **Opsi Terbaik Tanpa Tambah Dana.** 3x lebih efektif dibanding menaikkan plafon Email. |
| **3** | **Menurunkan Batas Minimal Google Ads** | **+0.019 konversi** | USD 0 – USD 15,000 | **Efisiensi Biaya Peluang.** Jika tidak terikat kontrak, alihkan dana minimum ke kanal utama. |
| **4** | **Menaikkan Batas Maksimal Email** | **+0.014 konversi** | USD 15,000 – USD 45,000 | **Prioritas Sekunder.** Pertimbangkan setelah plafon Website dilonggarkan. |
| **5** | **Menurunkan Batas Minimal YouTube** | **+0.010 konversi** | USD 0 – USD 15,000 | **Evaluasi Kontrak.** Pertimbangkan pengurangan bertahap bila tidak wajib tayang. |
| **6** | **Menurunkan Batas Minimal Instagram** | **+0.003 konversi** | USD 0 – USD 15,000 | **Dampak Sangat Kecil.** Lebih baik tetap dipertahankan di USD 5,000. |
| **7** | **Mengubah Target Impresi Minimal** | **0.000 konversi** | Hingga 50,856 impresi | **Tidak Perlu Diubah.** Target 48,340 impresi sudah terlampaui dengan aman. |

---

### Keputusan 3: Panduan Penyesuaian Jika Total Anggaran Berubah

Gunakan panduan berikut apabila perusahaan perlu melakukan efisiensi (pemangkasan) atau ekspansi (penambahan) anggaran di kuartal mendatang:

| Skenario Anggaran | Total Anggaran | Estimasi Konversi | Hasil per Tambahan USD 1,000 | Tindakan Operasional Tim Pemasaran |
| :--- | :---: | :---: | :---: | :--- |
| **Pemangkasan Besar (-30%)** | USD 70,000 | 285.98 | 4.078 konversi | Target 48,340 impresi tidak tercapai; wajib sesuaikan target impresi dan fokus ke Website & Email. |
| **Pemangkasan Menengah (-10%)** | USD 90,000 | 367.55 | 4.064 konversi | **Titik Kritis Bawah:** Facebook menyentuh batas minimal (USD 5,000); pemangkasan lanjut memotong Email. |
| **Batas Aman Target Impresi (-5%)** | USD 95,053 | 388.08 | 4.064 konversi | **Batas Minimal Aman:** Jangan potong anggaran di bawah angka ini jika target 48,340 impresi bersifat wajib. |
| **Anggaran Saat Ini (0%)** | **USD 100,000** | **408.19** | **4.064 konversi** | Jalankan komposisi alokasi optimal utama (Keputusan 1). |
| **Ekspansi Optimal (+20%)** | USD 120,000 | 489.47 | 4.061 konversi | **Titik Kritis Atas:** Salurkan seluruh tambahan USD 20,000 ke Facebook hingga penuh di USD 35,000. |
| **Ekspansi Lanjutan (+30%)** | USD 130,000 | 530.08 | 4.061 konversi | Kelebihan dana di atas USD 120,000 dialihkan ke **Instagram** (naik menjadi USD 15,000). |

---

### Keputusan 4: Pemantauan Risiko & Aturan Realokasi Mingguan

Tabel berikut menjadi batas peringatan dini bagi tim operasional untuk segera memindahkan dana apabila performa kanal di lapangan berubah:

| Kanal Pemasaran | Batas Aman Penurunan Performa | Batas Aman Kenaikan Performa | Tingkat Risiko | Aturan Tindakan Cepat |
| :--- | :---: | :---: | :---: | :--- |
| **Website** | Hingga 1.00% | Tidak terbatas | **Rendah (Stabil)** | Pertahankan di USD 35,000; tinjau ulang hanya jika performa turun lebih dari 1.00%. |
| **Email** | Hingga 0.34% | Tidak terbatas | **Menengah** | Pertahankan di USD 35,000; pindahkan sebagian dana ke Facebook bila turun melebihi 0.34%. |
| **Facebook** | Hingga 0.07% | Hingga 0.35% | **Tinggi (Sangat Sensitif)** | Pantau tiap minggu; bila turun di atas 0.07%, pindahkan USD 15,000 ke Instagram. Bila naik di atas 0.35%, naikkan ke USD 35,000 menggantikan Email. |
| **Instagram** | Tidak terbatas | Hingga 0.07% | **Tinggi (Peluang Cepat)** | Pantau tiap minggu; bila naik lebih dari 0.07%, segera naikkan dari USD 5,000 menjadi USD 15,000 menggantikan Facebook. |
| **YouTube** | Tidak terbatas | Hingga 0.24% | **Rendah** | Pertahankan di USD 5,000 kecuali performa meningkat di atas 0.24%. |
| **Google Ads** | Tidak terbatas | Hingga 0.47% | **Rendah** | Pertahankan di USD 5,000 kecuali performa meningkat di atas 0.47%. |

---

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
