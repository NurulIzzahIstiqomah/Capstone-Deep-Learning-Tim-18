# Catatan Pembanding Non-DL (Histogram Warna + HOG + Random Forest) — Sprint 2

## 1. Ablation Fitur & Koreksi Lampu (seed 1, data primer `n_val = 91`)

| Varian | Fitur | `val_acc` | `val_macro_f1` | `val_f1_alat` | F1 Kipas | F1 Pompa | F1 Lampu | Keterangan |
|---|---|---|---|---|---|---|---|---|
| `N0` | Warna (24) + HOG (32) = 56 | 0.8352 | 0.8330 | 0.9456 | 0.9655 | 0.8713 | 1.0000 | Tanpa kisi & gerak |
| `N0b` | Warna + kisi (16) + HOG = 72 | 0.7692 | 0.7618 | 0.9189 | 0.9412 | 0.8155 | 1.0000 | Tanpa fitur gerak |
| **`N1` (akhir)** | **Warna + kisi + HOG + gerak = 88** | **0.8571** | **0.8576** | **0.9464** | **0.9412** | **0.8980** | **1.0000** | **Terbaik (dipilih 3 seed)** |
| `L0` (mentah) | N1 sebelum `koreksi_lampu` | 0.8571* | 0.8576* | 0.9464* | 0.9412 | 0.8980 | **0.0000** *(fisik)* | Salah visual (terbalik) |

> *\*`L0` mendapat 1,00 terhadap perintah mentah yang terbalik, namun terhadap keadaan fisik visual bohlam mendapat `F1 lampu = 0,0000` (`val_acc fisik = 0,0000`).*

**Kesimpulan ablation:** Penambahan fitur gerak (`N1`) menaikkan F1 pompa (`0,8713 → 0,8980`) dan ketepatan utuh (`0,8352 → 0,8571`), sementara koreksi lampu ke keadaan fisik (`L1`) wajib agar prediksi sesuai kondisi visual.

## 2. Konfigurasi Akhir — Tiga Seed (`1, 2, 3`)

| Model | Seed 1 | Seed 2 | Seed 3 | Rerata ± Simpangan Baku |
|---|---|---|---|---|
| **Non-DL (`N1`, RF 300 pohon)** — `val_acc` | 0.8571 | 0.8462 | 0.8571 | **`0.8535 ± 0.0063`** |
| **Non-DL (`N1`, RF 300 pohon)** — `val_macro_f1` | 0.8576 | 0.8454 | 0.8554 | **`0.8528 ± 0.0065`** |
| **Non-DL (`N1`, RF 300 pohon)** — `val_f1_alat` | 0.9464 | 0.9357 | 0.9387 | **`0.9403 ± 0.0055`** |
| Baseline Starter (`src.common.baseline`) — `val_acc` | 0.2198 | 0.4505 | 0.3956 | `0.3553 ± 0.1205` |
| Baseline Starter (`src.common.baseline`) — `val_f1_alat` | 0.6951 | 0.8331 | 0.6835 | `0.7372 ± 0.0832` |

- `data_hash`: `a44354239162df3006c8b433520854ef`; `--final` (data uji) tidak dijalankan.
- Angka `val_f1_alat = 0,9403 ± 0,0055` (`val_acc = 0,8535 ± 0,0063`) menjadi **batas bawah** pembanding yang harus dilampaui jalur DL.
