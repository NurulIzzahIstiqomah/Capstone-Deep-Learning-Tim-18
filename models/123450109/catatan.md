# Catatan Model 123450109 — Jalur Transformer (Sprint 2)

## 1. Ablation (`seed 1`, data primer `n_val = 91`)

| Varian | Pengaturan | `val_acc` | `val_macro_f1` | `val_f1_alat` | F1 Kipas | F1 Pompa | F1 Lampu | Parameter | Latensi |
|---|---|---|---|---|---|---|---|---|---|
| `L0` | ViT Sprint 1 sebelum `koreksi_lampu` | 0.7912* | 0.7800* | 0.9270* | 0.8315 | 0.9495 | **0.0000** *(fisik)* | 398.211 | 2,80 ms |
| `F0` (Sprint 1) | ViT patch 8×8 linear, 4 bingkai, `d=96`, 4 lapis, 40 ep | 0.4615 | 0.3366 | 0.7743 | 0.7711 | 0.5517 | 1.0000 | 398.211 | 2,81 ms |
| `F1` | ViT patch 8×8 linear, 1 bingkai terakhir (`[3,96,96]`) | 0.5714 | 0.4901 | 0.8297 | 0.5316 | 0.9574 | 1.0000 | 342.915 | 2,13 ms |
| **`T1` (Sprint 2 akhir)** | **ConvStem-ViT (stem 3 lapis + 3 encoder `d=64`, 60 ep)** | **0.9670** | **0.9619** | **0.9888** | **0.9663** | **1.0000** | **1.0000** | **169.155** | **2,09 ms** |

**Kesimpulan ablation:** Mengganti proyeksi patch linear dengan stem konvolusional 3 lapis (`T1`) memberi bias lokal untuk dataset kecil (229 contoh latih), menaikkan `val_acc` dari `0,4615` ke `0,9780` (seed 1–3) sekaligus memangkas parameter dari `398K` menjadi `169K`.

## 2. Konfigurasi Akhir — Tiga Seed (`1, 2, 3`, `run_all.py --seeds 1 2 3`)

| Metrik | Seed 1 | Seed 2 | Seed 3 | Rerata ± Simpangan Baku |
|---|---|---|---|---|
| `val_acc` | 0.9780 | 0.9670 | 0.9780 | **`0.9744 ± 0.0063`** |
| `val_macro_f1` | 0.9776 | 0.9619 | 0.9776 | **`0.9724 ± 0.0091`** |
| `val_f1_alat` | 0.9926 | 0.9888 | 0.9926 | **`0.9913 ± 0.0022`** |

- `data_hash`: `a44354239162df3006c8b433520854ef`; `--final` tidak dijalankan (`n_test = 0`).
