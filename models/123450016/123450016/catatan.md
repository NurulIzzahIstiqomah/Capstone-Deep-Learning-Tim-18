# Catatan Model 123450016 — Jalur RNN (Sprint 2)

## 1. Ablation (`seed 1`, data primer `n_val = 91`)

| Varian | Pengaturan | `val_acc` | `val_macro_f1` | `val_f1_alat` | F1 Kipas | F1 Pompa | F1 Lampu | Parameter | Latensi |
|---|---|---|---|---|---|---|---|---|---|
| `L0` | Sprint 1 LSTM sebelum `koreksi_lampu` | 0.4176* | 0.2903* | 0.8422* | 0.8302 | 0.6963 | **0.0000** *(fisik)* | 57.171 | 4,02 ms |
| `F0` (Sprint 1) | CNN-LSTM + `AdaptiveAvgPool2d(1)`, 4 bingkai, 25 ep | 0.4835 | 0.3213 | 0.8245 | 0.9167 | 0.5567 | 1.0000 | 57.171 | 4,33 ms |
| `F1` | CNN-LSTM + `AdaptiveAvgPool2d(1)`, 1 bingkai (`T=1`) | 0.4615 | 0.3183 | 0.8519 | 0.8889 | 0.6667 | 1.0000 | 57.171 | 1,61 ms |
| **`R1` (Sprint 2 akhir)** | **CNN-GRU + `AdaptiveAvgPool2d(2)`, 50 ep, lr `1e-3`** | **0.9780** | **0.9776** | **0.9926** | **0.9778** | **1.0000** | **1.0000** | **85.715** | **4,24 ms** |

**Kesimpulan ablation:** Kegagalan Sprint 1 disebabkan oleh `AdaptiveAvgPool2d(1)` yang mencampur letak spasial lampu–kipas–pompa sebelum masuk RNN; menjaga kisi spasial `2×2` dengan GRU (`R1`) menaikkan F1 pompa dari `0,5567` ke `1,0000`.

## 2. Konfigurasi Akhir — Tiga Seed (`1, 2, 3`, `run_all.py --seeds 1 2 3`)

| Metrik | Seed 1 | Seed 2 | Seed 3 | Rerata ± Simpangan Baku |
|---|---|---|---|---|
| `val_acc` | 0.9780 | 0.9780 | 0.9780 | **`0.9780 ± 0.0000`** |
| `val_macro_f1` | 0.9776 | 0.9776 | 0.9776 | **`0.9776 ± 0.0000`** |
| `val_f1_alat` | 0.9926 | 0.9926 | 0.9926 | **`0.9926 ± 0.0000`** |

- `data_hash`: `a44354239162df3006c8b433520854ef`; `--final` tidak dijalankan (`n_test = 0`).
