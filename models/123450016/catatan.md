# Catatan model 123450016 (Jalur RNN: CNN-LSTM)

## Masukan & Keluaran
- Masukan: `[N, 12, 96, 96]` dipecah menjadi urutan `T = 4` bingkai `[N, 4, 3, 96, 96]` agar encoder CNN memproses tiap bingkai sebelum `LSTM(64)` memodelkan urutan waktu.
- Keluaran: `3` logit sigmoid (`KodekBiner(["kipas", "pompa", "lampu"])`), didekode ke kode `0–7` untuk `src.common.evaluate`.

## Alasan optimizer
- Mengikuti `src.tim.latih`: AdamW (`lr=2e-3`, `weight_decay=1e-4`) dengan penjadwal `CosineAnnealingLR` selama 25 epoch agar perbandingan antarjalur konsisten.

## Regularisasi
- `BatchNorm2d` pada tiap blok konvolusi, `weight_decay=1e-4`, dan `Dropout(0.2)` sebelum lapisan linear akhir.

## Pencarian hyperparameter (tabel)
| Konfigurasi | Epoch | LR | Batch | Unit LSTM | Dropout | Val F1 (simulasi) | Catatan |
|---|---|---|---|---|---|---|---|
| awal | 25 | 2e-3 | 32 | 64 | 0.2 | 1.0000 | Uji data simulasi (epoch terbaik 7, 57.171 parameter, latensi 5,55 ms) |

## Ablation (>= 2)
- Rencana Sprint 2: encoder per bingkai lebih besar (`3 -> 32 -> 64 -> 128`) dan perbandingan 1 bingkai vs 4 bingkai untuk menguji kontribusi urutan waktu.

## Hasil 3 seed konfigurasi akhir
- Menyusul pada data meja asli (Sprint 2).
