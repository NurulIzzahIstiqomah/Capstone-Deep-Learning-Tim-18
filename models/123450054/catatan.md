# Catatan model 123450054 (Jalur CNN)

## Masukan & Keluaran
- Masukan: `[N, 12, 96, 96]` (4 bingkai RGB berurutan ditumpuk pada kanal, potongan wilayah alat `96×96`).
- Keluaran: `3` logit sigmoid (`KodekBiner(["kipas", "pompa", "lampu"])`, didekode ke kode `0–7` untuk `src.common.evaluate`).

## Alasan optimizer
- Mengikuti `src.tim.latih`: AdamW (`lr=2e-3`, `weight_decay=1e-4`) dengan penjadwal `CosineAnnealingLR` selama 25 epoch agar perbandingan antarjalur adil.

## Regularisasi
- `BatchNorm2d` pada setiap blok konvolusi, `weight_decay=1e-4`, dan `Dropout(0.2)` sebelum lapisan linear akhir.

## Pencarian hyperparameter (tabel)
| Konfigurasi | Epoch | LR | Batch | Dropout | Val F1 (simulasi) | Catatan |
|---|---|---|---|---|---|---|
| awal | 25 | 2e-3 | 32 | 0.2 | 1.0000 | Uji data simulasi (epoch terbaik 3, 244.163 parameter, latensi 4,12 ms) |

## Ablation (>= 2)
- Rencana Sprint 2: perbandingan 1 bingkai vs 4 bingkai (menguji apakah gerak antarbingkai membantu untuk kipas/pompa).

## Hasil 3 seed konfigurasi akhir
- Menyusul pada data meja asli (Sprint 2).
