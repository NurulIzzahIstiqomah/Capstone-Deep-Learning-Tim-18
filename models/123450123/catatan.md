# Catatan Model 123450123 — Jalur Autoencoder / AE (Sprint 2)

## 1. Ablation (`seed 1`, data primer `n_val = 91`)

| Varian | Pengaturan | `val_acc` | `val_macro_f1` | `val_f1_alat` | F1 Kipas | F1 Pompa | F1 Lampu | Parameter | Latensi |
|---|---|---|---|---|---|---|---|---|---|
| `L0` | AE Sprint 1 sebelum `koreksi_lampu` | 0.3077* | 0.1539* | 0.7643* | 0.6929 | 0.6000 | **0.0000** *(fisik)* | 42.947 | 0,91 ms |
| `F0` (Sprint 1) | AE + `AdaptiveAvgPool2d(1)`, 4 bingkai, 25/30 ep | 0.2637 | 0.1045 | 0.7506 | 0.6519 | 0.6000 | 1.0000 | 42.947 | 0,79 ms |
| `F1` | AE + `AdaptiveAvgPool2d(1)`, 1 bingkai terakhir | 0.3516 | 0.1857 | 0.7611 | 0.6833 | 0.6000 | 1.0000 | 40.355 | 0,82 ms |
| **`A1` (Sprint 2 akhir)** | **AE + `AdaptiveAvgPool2d(2)`, 30/50 ep** | **0.3187** | **0.1920** | **0.7614** | **0.7273** | **0.5570** | **1.0000** | **49.091** | **1,05 ms** |

**Kesimpulan ablation:** Meski pooling `2×2` (`A1`) memperbaiki F1 kipas (`0,6519 → 0,7273`) dan `val_macro_f1` (`0,1045 → 0,1920`), fitur rekonstruksi MSE tanpa supervisi tetap tertinggal jauh dari pembanding non-DL (`0,9403`) sehingga AE hanya berfungsi sebagai diagnostik (bukan kandidat B-min).

## 2. Konfigurasi Akhir — Tiga Seed (`1, 2, 3`)

| Metrik | Seed 1 | Seed 2 | Seed 3 | Rerata ± Simpangan Baku |
|---|---|---|---|---|
| `val_acc` | 0.3187 | 0.2637 | 0.3956 | **`0.3260 ± 0.0663`** |
| `val_macro_f1` | 0.1920 | 0.1380 | 0.2632 | **`0.1977 ± 0.0628`** |
| `val_f1_alat` | 0.7614 | 0.6925 | 0.7782 | **`0.7440 ± 0.0454`** |

- `data_hash`: `a44354239162df3006c8b433520854ef`; `--final` tidak dijalankan (`n_test = 0`).
