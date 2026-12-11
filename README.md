# Tim 18 — Status Alat (Kipas, Pompa, Lampu) dari Citra

Repositori **Capstone Deep Learning** (Program Studi Sains Data ITERA) untuk mengklasifikasikan kondisi fisik **kipas**, **pompa air**, dan **lampu meja** secara multi-label dari urutan citra ROI kamera meja pada berbagai pencahayaan ruangan.

> **Status saat ini:** **Sprint 2 selesai (L1 — DoD A & Purwarupa B-min lengkap)**. Seluruh eksperimen memakai data sesi primer tanpa pengambilan ulang dan data uji blok `"jendela/tirai terbuka"` masih terkunci (`n_test = 0`, `--final` belum dijalankan).

---

## 1. Pertanyaan yang Dijawab & Gambaran Kasus

Apakah model ringan dari citra potongan wilayah alat (`96 × 96`) mampu mengenali status fisik **kipas**, **pompa**, dan **lampu** secara serempak lebih baik daripada pembanding fitur klasik (`non-DL`) maupun tebakan mayoritas, termasuk apakah urutan **4 bingkai** diperlukan untuk mendeteksi kipas berputar dan seberapa besar efisiensi **CNN** vs **Transfer Learning (TL)** untuk purwarupa?

---

## 2. Data Meja & Protokol Evaluasi

- **Sumber data:** Sesi eksperimen meja `sesi-20261117-111347` (17 Nov 2026, `data/MANIFEST.json` memuat `2.216` berkas dengan `data_hash = a44354239162df3006c8b433520854ef`).
- **Pembersihan & pemisahan anti-bocor:**
  - Dari `144` kondisi (3 blok cahaya × 8 kombinasi alat × 6 ulangan), **`28` kondisi dikeluarkan** karena status ESP32 (`aktuator.csv`) berbeda dari perintah (Wi-Fi ESP32 putus 5 kali) → tersisa **`460` contoh** jendela (`229` latih / `91` validasi / `140` uji).
  - Pemisahan dilakukan per **blok cahaya ruang**: blok `"jendela/tirai terbuka"` (`140` contoh) dikunci sebagai set uji (`--final` belum dibuka); blok `"lampu ruang mati"` dan `"lampu ruang menyala"` dibagi per ulangan (`[3..6]` latih, `[1, 2]` validasi).
  - Normalisasi kanal dihitung **dari data latih saja**.
- **Koreksi lampu ke keadaan fisik (`sesi.koreksi_lampu`):** Sensor BH1750 mencatat median **`231,7 lux`** saat perintah lampu `0` vs **`60,8 lux`** saat perintah `255` di ketiga blok cahaya, dan foto kamera membuktikan bohlam menyala pada perintah `0` (`f000029.jpg`) dan mati pada perintah `255` (`f000043.jpg`). Kolom `lampu` otomatis dibalik ke **keadaan fisik** agar selaras dengan apa yang dilihat kamera dan manusia.
- **Masukan & metrik:** Potongan ROI alat `(0.02, 0.25, 0.85, 0.85)` diubah ke RGB `96 × 96` (4 bingkai berurutan selang 0,5 s → tensor `[12, 96, 96]`). Metrik utama adalah **`val_f1_alat`** (F1 rata-rata 3 alat), ketepatan utuh **`val_acc`**, dan **`val_macro_f1`** across **3 seed (`1, 2, 3`)**. Rincian lengkap ada di [`src/protokol/PROTOKOL.md`](src/protokol/PROTOKOL.md).

---

## 3. Jalur yang Dibandingkan & Hasil Tiga Seed (`run_all.py --seeds 1 2 3`)

Angka di bawah dibangkitkan langsung oleh `python run_all.py --seeds 1 2 3` pada validasi (`n_val = 91`, `data_hash = a44354239162df3006c8b433520854ef`, `n_test = 0`) — lihat [`reports/hasil_komparasi.md`](reports/hasil_komparasi.md) dan [`reports/kesalahan.md`](reports/kesalahan.md):

| Folder | Jalur Model | Seed | `val_acc` (rerata ± sb) | `val_macro_f1` (rerata ± sb) | `val_f1_alat` (rerata ± sb) | Parameter | Latensi PyTorch | Catatan |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `baseline` | Regresi logistik NumPy starter | 1 | `0.2198` | `0.1002` | `0.695` | — | — | Batas bawah starter *(3 seed: `0.3553 ± 0.1205`)* |
| `non-dl` | Histogram warna + kisi + HOG + gerak → RF | `1, 2, 3` | `0.8535 ± 0.0063` | `0.8528 ± 0.0065` | `0.9403 ± 0.0055` | — | — | Pembanding non-DL resmi (`N1`) |
| `123450054` | **CNN** (4 blok Conv 2D) — **B-min** | `1, 2, 3` | `0.9744 ± 0.0063` | `0.9733 ± 0.0075` | **`0.9915 ± 0.0020`** | `244.163` | `4,46 ms` | **Dipilih sebagai purwarupa B-min** (`975,8 KB` ONNX) |
| `123450004` | **TL** (`MobileNetV3-Small`) | `1, 2, 3` | `0.9780 ± 0.0110` | `0.9762 ± 0.0113` | `0.9927 ± 0.0036` | `1.520.970` | `7,12 ms` | Metrik setara CNN, ONNX `6,4×` lebih besar (`6.282,9 KB`) |
| `123450016` | **RNN** (`CNN-GRU`, pool spasial `2×2`) | `1, 2, 3` | **`0.9780 ± 0.0000`** | **`0.9776 ± 0.0000`** | `0.9926 ± 0.0000` | `85.715` | `4,48 ms` | Melonjak dari Sprint 1 (`0.4835 → 0.9780`) |
| `123450109` | **Transformer** (`ConvStem-ViT`) | `1, 2, 3` | `0.9744 ± 0.0063` | `0.9724 ± 0.0091` | `0.9913 ± 0.0022` | `169.155` | `2,79 ms` | Melonjak dari Sprint 1 (`0.4615 → 0.9744`) |
| `123450123` | **AE** (diagnostik, pool `2×2`) | `1, 2, 3` | `0.3260 ± 0.0662` | `0.1978 ± 0.0628` | `0.7440 ± 0.0454` | `49.091` | `0,82 ms` | Fitur rekonstruksi kalah dari Non-DL |

**Temuan ablation kunci:**
1. **`L0` vs `L1` (koreksi lampu):** memakai label perintah mentah tanpa koreksi memberi `F1 lampu fisik = 0,0000` di kamera pada semua jalur (`val_acc fisik = 0,0000`).
2. **`1` vs `4` bingkai:** pada CNN dan TL, `1` bingkai (`0,9780 / 0,9926`) menyamai `4` bingkai (`0,9780 / 0,9926–0,9928`), karena putaran kipas lebih cepat dari kamera `2 fps` sehingga kipas menyala tampak sebagai bilah kabur pada satu bingkai.

---

## 4. Purwarupa B-min (ONNX CNN)

- **Jalur terpilih:** **CNN (`123450054`)** → [`purwarupa/cnn_t18.onnx`](purwarupa/cnn_t18.onnx) + [`purwarupa/norm_cnn.npz`](purwarupa/norm_cnn.npz) + [`purwarupa/inferensi.py`](purwarupa/inferensi.py).
- **Alasan pemilihan (F1 + ukuran/latensi):**
  - CNN mencapai `val_f1_alat = 0,9915 ± 0,0020` (`val_acc = 0,9744 ± 0,0063`) — setara dengan TL (`0,9927 ± 0,0036`; beda `< 1` contoh pada `n_val = 91`), sekaligus mengungguli pembanding Non-DL (`0,9403 ± 0,0055`) secara telak pada pompa (`1,00` vs `0,88`).
  - Saat diekspor ke ONNX mandiri, ukuran berkas CNN hanya **`975,8 KB`** (`+ 0,6 KB` normalisasi = `976,4 KB`) dengan latensi CPU satu contoh **`1,50 ms` rerata** (`p95: 1,68 ms`), **6,4× lebih ringan** daripada ONNX TL (`6.282,9 KB`, `2,10 ms`).
- **5 contoh inferensi pada data validasi (bukan data uji; label lampu sudah keadaan fisik):**

| No | Indeks Val | Kondisi | Cahaya Ruang | Label Fisik (Kipas / Pompa / Lampu) | Prediksi ONNX (Kipas / Pompa / Lampu) | Probabilitas `[K, P, L]` | Cocok |
|---|---|---|---|---|---|---|---|
| 1 | `val[35]` | `#033` | `lampu ruang menyala` | `MATI / MATI / MATI` | `MATI / MATI / MATI` | `[0.085, 0.050, 0.022]` | YA |
| 2 | `val[59]` | `#115` | `lampu ruang mati` | `MATI / NYALA / MATI` | `MATI / NYALA / MATI` | `[0.082, 0.944, 0.016]` | YA |
| 3 | `val[73]` | `#124` | `lampu ruang mati` | `NYALA / MATI / NYALA` | `NYALA / MATI / NYALA` | `[0.980, 0.050, 0.987]` | YA |
| 4 | `val[41]` | `#037` | `lampu ruang menyala` | `NYALA / NYALA / MATI` | `NYALA / NYALA / MATI` | `[0.990, 0.958, 0.014]` | YA |
| 5 | `val[57]` | `#047` | `lampu ruang menyala` | `NYALA / NYALA / NYALA` | `NYALA / NYALA / NYALA` | `[0.979, 0.942, 0.984]` | YA |

*Uji inferensi citra tunggal (`--gambar`) pada foto kamera sesi juga konsisten secara visual: `f000029.jpg` (lampu fisik menyala, `237,5 lux`) → `{'kipas': False, 'pompa': False, 'lampu': True}` (`p_lampu = 0,9911`); `f000043.jpg` (lampu fisik mati, `55,8 lux`) → `{'kipas': False, 'pompa': False, 'lampu': False}` (`p_lampu = 0,0178`).*

---

## 5. Batas Berlaku Data

1. Ukuran set validasi relatif kecil (`n_val = 91`), sehingga pergeseran `1` contoh bernilai ±`1,1%` akurasi.
2. Selisih sensor lux BH1750 antar ketiga blok cahaya ruang di sesi ini sangat tipis (`reports/mutu-data.md`).
3. Blok uji `"jendela/tirai terbuka"` (`140` contoh) masih terkunci (`n_test = 0`); ketahanan lintas blok penuh baru diukur saat `--final`.
4. Pemotongan ROI memakai koordinat statis kamera meja sesi `sesi-20261117-111347`.

---

## 6. Cara Menjalankan Ulang (Reproduksi dari Nol)

> Dataset sesi meja (`data/sesi-20261117-111347/`, ±192 MB) tidak di-commit ke Git; hanya [`data/MANIFEST.json`](data/MANIFEST.json) yang ada di repo. Unduh arsip `data-primer-t18.zip` dari kartu *Data meja* atau GitHub Release `data-primer-v1`, lalu ekstrak ke folder `data/` sehingga path `data/sesi-20261117-111347/` terbentuk.

```bash
cd Capstone-Deep-Learning-Tim-18
python -m venv .venv && source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Data (satu kali)
mkdir -p data/sesi-20261117-111347
# ekstrak sesi-20261117-111347 dari kartu Data meja (atau Release data-primer-v1)
# cocokkan data/MANIFEST.json

python -m src.protokol.mutu          # arah lampu, kondisi dikeluarkan
python -m pytest -q

# DoD A (3 seed)
python run_all.py --seeds 1 2 3

python -m src.protokol.analisis

# DoD B (Purwarupa B-min ONNX)
python purwarupa/inferensi.py --validasi
# atau pada citra kamera:
# python purwarupa/inferensi.py --gambar path/ke/bingkai.jpg
```

---

## 7. Anggota Tim & Tautan Dokumen

| Nama | NIM | Jalur / Peran |
|---|---|---|
| **Nurul Izzah Istiqomah** | `123450054` | CNN, Integrator, Purwarupa B-min |
| **Luthfia Laila Ramadhani** | `123450004` | Transfer Learning (`MobileNetV3-Small`) |
| **Refa Destiny Pranata** | `123450016` | RNN (`CNN-GRU`) |
| **Kevin Antoni Junior** | `123450109` | Transformer (`ConvStem-ViT`), Penjaga Data, Koordinator, Non-DL |
| **Hanifah Inaya Sani** | `123450123` | Autoencoder (AE) |

- Laporan lengkap tim: [`reports/tim.md`](reports/tim.md)
- Tabel komparasi & analisis validasi: [`reports/hasil_komparasi.md`](reports/hasil_komparasi.md) & [`reports/kesalahan.md`](reports/kesalahan.md)
- Protokol evaluasi beku: [`src/protokol/PROTOKOL.md`](src/protokol/PROTOKOL.md)
- Catatan penggunaan AI: [`AI_LOG.md`](AI_LOG.md)
