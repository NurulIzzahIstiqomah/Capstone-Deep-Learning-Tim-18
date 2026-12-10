# Catatan Model 123450004 — Jalur TL MobileNetV3-Small (Sprint 2)

## 1. Ablation & Perbandingan ONNX ke CNN (`seed 1`, data primer `n_val = 91`)

| Varian | Pengaturan | `val_acc` | `val_macro_f1` | `val_f1_alat` | F1 Kipas | F1 Pompa | F1 Lampu | Parameter | Ukuran / Latensi ONNX |
|---|---|---|---|---|---|---|---|---|---|
| `L0` | Sebelum `koreksi_lampu` (perintah terbalik) | 0.9670* | 0.9643* | 0.9891* | 0.9778 | 0.9895 | **0.0000** *(fisik)* | 1.520.970 | — |
| **`M1` / `F0` (akhir)** | **TL MobileNetV3 4 bingkai + `koreksi_lampu`** | **0.9780** | **0.9776** | **0.9928** | **0.9888** | **0.9895** | **1.0000** | **1.520.970** | **6.282,9 KB / 2,10 ms** *(PyTorch 15,99 ms)* |
| `F1` | TL MobileNetV3 1 bingkai terakhir | 0.9780 | 0.9776 | 0.9926 | 0.9778 | 1.0000 | 1.0000 | 1.520.931 | PyTorch 12,21 ms |
| `M0` (pembanding) | CNN kecil (`123450054`, 4 bingkai) | 0.9780 | 0.9776 | 0.9926 | 0.9778 | 1.0000 | 1.0000 | 244.163 | **976,2 KB / 1,82 ms** *(PyTorch 4,78 ms)* |

**Kesimpulan ablation:** TL (`0,9928`) hampir identik dengan CNN (`0,9926`), tetapi model ONNX TL berukuran **6,4× lebih besar** (`6.282,9 KB` vs `976,2 KB`) dan lebih lambat (`2,10 ms` vs `1,82 ms`), sehingga CNN lebih layak dipilih untuk purwarupa B-min.

## 2. Konfigurasi Akhir — Tiga Seed (`1, 2, 3`)

| Metrik | Seed 1 | Seed 2 | Seed 3 | Rerata ± Simpangan Baku |
|---|---|---|---|---|
| `val_acc` | 0.9780 | 0.9670 | 0.9890 | **`0.9780 ± 0.0110`** |
| `val_macro_f1` | 0.9776 | 0.9643 | 0.9867 | **`0.9762 ± 0.0113`** |
| `val_f1_alat` | 0.9928 | 0.9891 | 0.9963 | **`0.9927 ± 0.0036`** |

- `data_hash`: `a44354239162df3006c8b433520854ef`; `--final` tidak dijalankan (`n_test = 0`).
