# Catatan Model 123450054 — Jalur CNN (Sprint 2)

## 1. Ablation (`seed 1`, data primer `n_val = 91`)

| Varian | Pengaturan | `val_acc` | `val_macro_f1` | `val_f1_alat` | F1 Kipas | F1 Pompa | F1 Lampu | Parameter | Latensi / ONNX |
|---|---|---|---|---|---|---|---|---|---|
| `L0` | Sebelum `koreksi_lampu` (perintah terbalik) | 0.9670* | 0.9619* | 0.9888* | 0.9663 | 1.0000 | **0.0000** *(fisik)* | 244.163 | 5,86 ms |
| **`F0` (`L1`, akhir)** | **4 bingkai `[12, 96, 96]` + `koreksi_lampu`** | **0.9780** | **0.9776** | **0.9926** | **0.9778** | **1.0000** | **1.0000** | **244.163** | **4,78 ms** *(ONNX: 975,8 KB mandiri / 1,50 ms)* |
| `F1` | 1 bingkai terakhir `[3, 96, 96]` | 0.9780 | 0.9776 | 0.9926 | 0.9778 | 1.0000 | 1.0000 | 241.571 | 4,30 ms *(ONNX: 966,1 KB / 1,78 ms)* |

> *\*`L0` hanya cocok terhadap perintah mentah; terhadap visual bohlam fisik di kamera, `F1 lampu = 0,0000` (`val_acc fisik = 0,0000`).*

**Kesimpulan ablation:** Satu bingkai (`F1`) sudah menyamai 4 bingkai (`F0`) pada F1 kipas (`0,9778`) dan pompa (`1,0000`), membuktikan sinyal kipas tertangkap lewat bilah kabur dalam satu bingkai, sementara koreksi lampu (`L1`) wajib agar selaras secara visual.

## 2. Konfigurasi Akhir — Tiga Seed (`1, 2, 3`, `run_all.py --seeds 1 2 3`)

| Metrik | Seed 1 | Seed 2 | Seed 3 | Rerata ± Simpangan Baku |
|---|---|---|---|---|
| `val_acc` (ketepatan utuh) | 0.9780 | 0.9780 | 0.9670 | **`0.9744 ± 0.0063`** |
| `val_macro_f1` | 0.9776 | 0.9776 | 0.9647 | **`0.9733 ± 0.0075`** |
| `val_f1_alat` (F1 rata-rata 3 alat) | 0.9926 | 0.9926 | 0.9892 | **`0.9915 ± 0.0020`** |

- `data_hash`: `a44354239162df3006c8b433520854ef`; `--final` tidak dijalankan (`n_test = 0`).
- Dipilih sebagai **purwarupa B-min** (`purwarupa/cnn_t18.onnx`): metrik setara TL (`0,9915` vs `0,9927`) dengan ukuran ONNX mandiri **`975,8 KB`** (**6,4× lebih kecil** dari TL `6.282,9 KB`) dan latensi CPU **`1,50 ms`** (`p95: 1,68 ms`).
