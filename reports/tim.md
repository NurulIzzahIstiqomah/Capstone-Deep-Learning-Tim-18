# Laporan Tim 18 — Status Alat (Kipas, Pompa, Lampu) dari Citra (Sprint 2)

> **Catatan keterpisahan bukti:** Angka di bagian **Protokol** dan **Hasil** bersumber langsung dari `reports/mutu.json`, `reports/hasil_komparasi.md`, `reports/kesalahan.json`, `models/*/catatan.md`, dan `purwarupa/inferensi.py --validasi` (dengan `data_hash = a44354239162df3006c8b433520854ef`, `n_test = 0`, `--final` **belum** dijalankan). Bagian **Analisis** memisahkan fakta teramati dari interpretasi/dugaan mekanistik.

---

## 1. Ringkasan

- **Kasus:** Klasifikasi multi-label status tiga alat meja (**kipas**, **pompa**, **lampu**) dari urutan bingkai ROI kamera (`[12, 96, 96]`, 4 bingkai RGB selang 0,5 s) pada tiga kondisi cahaya ruangan.
- **Temuan utama Sprint 2 (satu kalimat):** Masukan `1` bingkai menyamai `4` bingkai (`val_acc = 0,9780` pada CNN/TL) karena sinyal kipas muncul sebagai bilah kabur satu bingkai; pada evaluasi 3 seed protokol beku, jalur **CNN (`123450054`)** meraih `val_f1_alat = 0,9915 ± 0,0020` (`val_acc = 0,9744 ± 0,0063`) dan dipilih sebagai **purwarupa B-min** karena setara dengan TL (`0,9927 ± 0,0036`) namun **6,4× lebih ringkas** dalam ONNX (`975,8 KB` vs `6.282,9 KB`) dengan latensi CPU **`1,50 ms`**.

---

## 2. Protokol Evaluasi & Koreksi Lampu

- **Sumber data & pemisahan:** Sesi meja `sesi-20261117-111347` (144 kondisi asli; 28 kondisi dikeluarkan karena status ESP32 `aktuator.csv` berbeda dari perintah akibat Wi-Fi putus 5 kali → tersisa **460 contoh**).
  - **Latih (`n = 229`):** blok `"lampu ruang mati"` dan `"lampu ruang menyala"`, ulangan 3–6.
  - **Validasi (`n = 91`):** blok yang sama, ulangan `[1, 2]`.
  - **Uji (`n = 140`, terkunci):** blok 1-2 `"jendela/tirai terbuka"` (`split.indeks` seed beku `2026`); **tidak disentuh** di Sprint 2 (`n_test = 0`, `--final` belum dijalankan).
- **Koreksi label lampu ke keadaan fisik (bukti lux & kamera):**
  - **Fakta (`reports/mutu.json`):** median lux BH1750 **turun** saat perintah lampu `255` (`60,8 lux`) dibanding perintah `0` (`231,7 lux`) di seluruh blok (`231,2 vs 60,8` jendela terbuka; `231,7 vs 60,8` lampu mati; `231,7 vs 61,7` lampu menyala).
  - **Fakta visual (`f000029.jpg` vs `f000043.jpg`):** kamera memperlihatkan bohlam **menyala** saat perintah `0` (`237,5 lux`) dan **mati** saat perintah `255` (`55,8 lux`); median kecerahan piksel ROI pada lampu fisik mati vs nyala adalah `142,4` vs `166,6`.
  - **Aturan (`src/protokol/sesi.py`):** `sesi.koreksi_lampu` otomatis membalik kolom `lampu` ke keadaan fisik agar model mengenali apa yang benar-benar terlihat di citra.
- **Masukan, praproses, metrik, seed:** Potongan wilayah alat `(0.02, 0.25, 0.85, 0.85)` ke RGB `96 × 96` (4 bingkai → `[12, 96, 96]`, dibuang 1 s awal); normalisasi (`mean`, `std`) dihitung **dari data latih saja**; metrik utama `val_f1_alat` (rata-rata F1 biner 3 alat), ketepatan utuh (`val_acc`), dan `val_macro_f1`; konfigurasi akhir dijalankan pada **seed 1, 2, 3** lewat `python run_all.py --seeds 1 2 3` (anggaran CPU ≤ 20 menit per run per seed).
- **Perubahan dari Sprint 1 (`PROTOKOL.md`):** Pemisahan, ukuran jendela default, koreksi lampu, dan normalisasi dibekukan identik dengan Sprint 1; ditambahkan kewajiban 3 seed dan minimal 2 ablation per jalur (termasuk `L0 vs L1` dan `1 vs 4 bingkai`), serta perbaikan bug pada `src/protokol/analisis.py` untuk mengabaikan folder `results/*_simulasi` (`len 128 ≠ 91`).

---

## 3. Hasil Eksperimen (`results/`, `seed 1, 2, 3`, `n_val = 91`)

### 3.1 Komparasi Tiga Seed (`reports/hasil_komparasi.md`)

| Folder | Jalur / Model | Seed | `val_acc` (rerata ± sb) | `val_macro_f1` (rerata ± sb) | `val_f1_alat` (rerata ± sb) | Parameter | Latensi PyTorch (ms) | Durasi / seed (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| *(penebak)* | Penebak mayoritas | — | `0.132` | — | `0.448` *(K 0.65, P 0.00, L 0.69)* | — | — | — |
| `baseline` | Baseline starter (`src.common.baseline`) | 1 *(3 seed: 0.3553 ± 0.1205)* | `0.2198` | `0.1002` | `0.695` *(3 seed: 0.7372 ± 0.0832)* | — | — | 1 |
| `non-dl` | Histogram warna + kisi + HOG + gerak → RF | `1, 2, 3` | **`0.8535 ± 0.0063`** | **`0.8528 ± 0.0065`** | **`0.9403 ± 0.0055`** *(batas bawah)* | — | — | 1 |
| `123450054` | **CNN** (4 blok Conv 2D) — **B-min** | `1, 2, 3` | `0.9744 ± 0.0063` | `0.9733 ± 0.0075` | **`0.9915 ± 0.0020`** | `244.163` | `4,46` *(ONNX `1,50 ms`)* | 144 |
| `123450004` | **TL** (`MobileNetV3-Small`) | `1, 2, 3` | `0.9780 ± 0.0110` | `0.9762 ± 0.0113` | `0.9927 ± 0.0036` | `1.520.970` | `7,12` *(ONNX `2,10 ms`)* | 30 |
| `123450016` | **RNN** (`CNN-GRU` + pool `2×2`) | `1, 2, 3` | **`0.9780 ± 0.0000`** | **`0.9776 ± 0.0000`** | `0.9926 ± 0.0000` | `85.715` | `4,48` | 366 |
| `123450109` | **Transformer** (`ConvStem-ViT`) | `1, 2, 3` | `0.9744 ± 0.0063` | `0.9724 ± 0.0091` | `0.9913 ± 0.0022` | `169.155` | `2,79` | 214 |
| `123450123` | **AE** (diagnostik, pool `2×2`) | `1, 2, 3` | `0.3260 ± 0.0662` | `0.1978 ± 0.0628` | `0.7440 ± 0.0454` | `49.091` | `0,82` | 92 |

### 3.2 F1 Rinci per Alat & Cahaya Ruang (`reports/kesalahan.json`, seed 3 akhir dari `run_all.py`)

| Ukuran | Mayoritas | Baseline | Non-DL | CNN (`123450054`) | TL (`123450004`) | RNN (`123450016`) | Transformer (`123450109`) | AE (`123450123`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **F1 kipas** | `0,65` | `0,63` | `0,94` | `0,98` | `0,99` | `0,98` | `0,98` | `0,81` |
| **F1 pompa** | `0,00` | `0,45` | `0,88` | **`1,00`** | **`1,00`** | **`1,00`** | **`1,00`** | **`0,52`** |
| **F1 lampu (fisik)** | `0,69` | `1,00` | `1,00` | `0,99` | `1,00` | `1,00` | `1,00` | `1,00` |
| **F1 rata-rata · lampu mati** | `0,48` | `0,64` | `0,96` | `1,00` | `1,00` | `1,00` | `1,00` | `0,86` |
| **F1 rata-rata · lampu menyala** | `0,43` | `0,73` | `0,92` | `0,98` | `0,99` | `0,99` | `0,99` | `0,75` |

### 3.3 Ringkasan Ablation Semua Jalur (`seed 1`, `n_val = 91`)

| Jalur | Varian Utama yang Diuji | Metrik Kunci (`val_acc` / `val_f1_alat` / rinci) | Kesimpulan Satu Kalimat |
|---|---|---|---|
| **Non-DL (`non-dl`)** | `N0` (56 fitur tanpa gerak) → `N1` (+gerak, 88 fitur) vs `L0` | `0.8352 / 0.9456` (`pompa 0.8713`) → `0.8571 / 0.9464` (`pompa 0.8980`); `L0` fisik = `0.0000` | Fitur gerak membantu non-DL pada pompa (`+0,027`), dan `koreksi_lampu` wajib untuk kesesuaian visual. |
| **CNN (`123450054`)** | `L0` vs `F0` (4 bingkai `L1`) vs `F1` (1 bingkai) | `F0`: `0.9780 / 0.9926` (`kipas 0.9778, pompa 1.0000`); `F1`: `0.9780 / 0.9926`; `L0` fisik = `0.0000` | 1 bingkai menyamai 4 bingkai pada kipas & pompa karena bilah kipas sudah tampak kabur dalam satu bingkai. |
| **TL (`123450004`)** | `L0` vs `F0` (4 bingkai) vs `F1` (1 bingkai) vs ONNX CNN | `F0`: `0.9780 / 0.9928`; `F1`: `0.9780 / 0.9926`; ONNX TL `6.282,9 KB / 2,10 ms` vs CNN `976,2 KB / 1,82 ms` | Akurasi TL setara CNN, namun ONNX TL 6,4× lebih besar sehingga tidak efisien untuk B-min. |
| **RNN (`123450016`)** | `F0` S1 (`pool 1×1`) vs `F1` (1 bingkai) vs `R1` (`GRU + pool 2×2`) | `0.4835 / 0.8245` (`pompa 0.5567`) → **`0.9780 / 0.9926`** (`pompa 1.0000`) | Mempertahankan kisi spasial `2×2` sebelum GRU menyelamatkan pemisahan pompa dari latar (`0,56 → 1,00`). |
| **Transformer (`123450109`)** | `F0` S1 (patch linear) vs `F1` (1 bingkai) vs `T1` (`ConvStem-ViT`) | `0.4615 / 0.7743` (`pompa 0.5517`) → `0.9670–0.9780 / 0.9888–0.9926` (`pompa 1.0000`), params `398K → 169K` | Stem konvolusional 3 lapis memberi bias lokal yang diperlukan ViT pada data latih kecil (`229` contoh). |
| **AE (`123450123`)** | `L0` vs `F0` S1 (`pool 1×1`) vs `F1` (1 bingkai) vs `A1` (`pool 2×2`) | `0.2637 / 0.7506` → `0.3187 / 0.7614` (3 seed `0.7440 ± 0.0454`) | Rekonstruksi MSE tanpa supervisi gagal menangkap pompa/kipas seakurat model terawasi (hanya diagnostik). |

> **Perhatian:** Pada seluruh jalur, varian `L0` (perintah lampu mentah) mendapat `F1 lampu = 1,0000` terhadap label mentah yang terbalik, namun mendapat **`F1 lampu fisik = 0,0000`** (`val_acc fisik = 0,0000`) bila dievaluasi terhadap kondisi bohlam yang sebenarnya terlihat manusia di kamera.

---

## 4. Analisis (Fakta vs Interpretasi & Dugaan)

1. **Mengapa lampu tidak membedakan model (Fakta + Interpretasi):**
   - *Fakta:* Hampir semua model — mulai dari `baseline` (`1,00`), `non-dl` (`1,00`), `AE` (`1,00`), hingga CNN/TL/RNN/Transformer (`0,99–1,00`) — memperoleh F1 lampu mendekati sempurna (`reports/kesalahan.json`). Perbedaan piksel global antara bohlam menyala dan mati sangat kontras (`kecerahan_lampu`: `142,4` vs `166,6`).
   - *Interpretasi:* Karena sinyal intensitas global lampu sangat dominan, model apa pun dapat menebak lampu dari rata-rata kecerahan saja. Oleh sebab itu, pembeda kinerja antar-arsitektur berada pada **pompa** dan **kipas**.
2. **Mengapa pompa paling sulit bagi non-DL dan AE, serta penyebab kegagalan Sprint 1 pada RNN/Transformer (Fakta + Interpretasi + Dugaan):**
   - *Fakta:* Di blok validasi `non-dl`, F1 kipas `0,94` dan lampu `1,00`, sedangkan F1 pompa hanya `0,88`. Pada AE `A1`, F1 pompa hanya `0,52`. Pada Sprint 1 (`F0`), RNN (`0,5567`) dan Transformer (`0,5517`) juga lemah khusus pada pompa.
   - *Interpretasi:* Wadah air pompa menempati area ROI yang jauh lebih kecil dan selisih kecerahan/gerak antarbingkai tipis (`gerak pompa 0,525 vs 0,588`). Ketika `AdaptiveAvgPool2d(1)` dipakai pada RNN/AE Sprint 1 atau patch linear besar pada ViT Sprint 1, fitur spasial wadah pompa tergencet oleh terang-gelap area lampu. Begitu kisi spasial dipertahankan (`pool 2×2` pada RNN `R1` dan stem konvolusional pada Transformer `T1`), F1 pompa langsung naik menjadi `1,00`.
3. **Mengapa 4 bingkai tidak unggul atas 1 bingkai pada kipas (Fakta + Interpretasi):**
   - *Fakta:* `mutu.json` mencatat gerak antarbingkai kipas hampir identik (`0,56` mati vs `0,57` nyala), dan pada ablation `1 vs 4 bingkai` baik CNN (`0,9778` vs `0,9778`) maupun TL (`0,9778` vs `0,9888`, beda 1 contoh) tidak menunjukkan lonjakan bermakna.
   - *Interpretasi:* Kamera merekam pada `2 fps` (selang `0,5 s`), jauh lebih lambat daripada putaran bilah kipas. Akibatnya putaran kipas sudah terekam sebagai **efek kabur gerak (motion blur)** di setiap bingkai tunggal, sehingga penumpukan 4 bingkai tidak menambah informasi diskriminatif bagi kipas. *Dugaan:* fitur gerak tetap membantu non-DL pada pompa (`N0 0,8713 → N1 0,8980`) karena riak air di wadah berubah perlahan pada skala 0,5 s.
4. **Perbandingan CNN vs TL vs Non-DL untuk B-min (Fakta):**
   - Selisih `val_f1_alat` 3 seed antara TL (`0,9927 ± 0,0036`) dan CNN (`0,9915 ± 0,0020`) hanyalah `0,0012` (setara kurang dari 1 contoh pada `n_val = 91`) dengan simpangan baku tumpang-tindih. Namun TL memakai `1.520.970` parameter (`6,2×` CNN) dan file ONNX-nya `6.282,9 KB` (**`6,4×` lebih besar** dari ONNX CNN `975,8 KB`).

---

## 5. Rekomendasi Purwarupa B-min & Batas Berlaku Data

- **Jalur B-min terpilih:** **CNN (`123450054`)** diekspor mandiri ke [`purwarupa/cnn_t18.onnx`](../purwarupa/cnn_t18.onnx) + [`purwarupa/norm_cnn.npz`](../purwarupa/norm_cnn.npz) + [`purwarupa/inferensi.py`](../purwarupa/inferensi.py).
  - **Metrik 3 seed:** `val_f1_alat = 0,9915 ± 0,0020`, `val_acc = 0,9744 ± 0,0063`, `val_macro_f1 = 0,9733 ± 0,0075` (ONNX seed 1 pada validasi: `val_acc = 0,9780`, `val_f1_alat = 0,9926`, beda logit maks terhadap PyTorch `2,62e-06`).
  - **Ukuran berkas:** **`975,8 KB`** (ONNX) + `0,6 KB` (statistik normalisasi) = **`976,4 KB`**.
  - **Latensi CPU (1 contoh `[1, 12, 96, 96]`):** **`1,50 ms` rerata** (`p95: 1,68 ms`) saat uji klon bersih (`1,07 ms` pada benchmark awal), serta ~`2 ms` end-to-end dari citra JPEG tunggal (`f000029.jpg` → lampu fisik nyala `0,9911`; `f000043.jpg` → lampu fisik mati `0,0178`).
  - **Kesesuaian visual:** Seluruh prediksi keluaran purwarupa sudah mengacu pada **keadaan fisik lampu** yang dilihat kamera/manusia (`koreksi_lampu`), bukan perintah skrip yang terbalik.
- **Batas berlaku data (wajib dicatat sesuai DoD):**
  1. **Validasi kecil (`n_val = 91`):** 1 salah prediksi menggeser akurasi ~`1,1%`, sehingga perbedaan `0,01` antara CNN, TL, RNN, dan Transformer pada validasi tidak cukup untuk menyimpulkan keunggulan mutlak.
  2. **Perbedaan cahaya antar-blok kecil:** pembacaan lux BH1750 antar tiga blok ruang hampir seragam (`reports/mutu-data.md`).
  3. **Blok uji belum dibuka (`n_test = 0`):** generalisasi ke blok `"jendela/tirai terbuka"` (140 contoh) baru akan diketahui saat evaluasi akhir (`--final`).
  4. **Ketergantungan ROI statis kamera:** potongan wilayah `(0.02, 0.25, 0.85, 0.85)` mengasumsikan posisi kamera dan meja tetap relatif stabil terhadap posisi acuan sesi.

---

## 6. Pembagian Kerja Tim (Sprint 2)

| Anggota | NIM | Jalur & Peran | Ablation Utama yang Dikerjakan | Bagian Laporan / Artefak yang Ditulis |
|---|---|---|---|---|
| **Nurul Izzah Istiqomah** | `123450054` | **CNN** & Integrator | `L0` vs `L1`, `1` vs `4` bingkai (`F0` vs `F1`), ekspor ONNX B-min | `models/123450054/catatan.md`, `purwarupa/*`, `reports/hasil_komparasi.md`, merge & uji klon bersih |
| **Luthfia Laila Ramadhani** | `123450004` | **TL (`MobileNetV3-Small`)** | `L0` vs `L1`, `1` vs `4` bingkai, perbandingan ukuran & latensi ONNX ke CNN | `models/123450004/catatan.md`, bagian perbandingan TL vs CNN & analisis biaya inferensi |
| **Refa Destiny Pranata** | `123450016` | **RNN (`CNN-GRU`)** | `L0` vs `L1`, `1` vs `4` bingkai, `pool 1×1` (LSTM S1) vs `pool 2×2` (GRU S2) | `models/123450016/model.py` & `catatan.md`, analisis sebab kegagalan Sprint 1 & gerak kipas |
| **Kevin Antoni Junior** | `123450109` | **Transformer**, **Penjaga Data**, **Koordinator**, **Non-DL** | `L0` vs `L1`, `1` vs `4` bingkai, patch linear vs `ConvStem-ViT`; Non-DL `N0` vs `N1` (+gerak) | `PROTOKOL.md`, `models/123450109/*`, `models/non-dl/*`, `README.md`, `reports/tim.md`, `AI_LOG.md` |
| **Hanifah Inaya Sani** | `123450123` | **Autoencoder (AE)** | `L0` vs `L1`, `1` vs `4` bingkai, `pool 1×1` vs `pool 2×2` (`A1`) | `models/123450123/model.py` & `catatan.md`, bagian analisis diagnostik batas fitur rekonstruksi MSE |
