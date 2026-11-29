# Catatan model 123450004 (Jalur TL: MobileNetV3-Small)

## Masukan & Keluaran
- Masukan: `[N, 12, 96, 96]` (4 bingkai RGB ditumpuk) → adaptor `Conv2d(12, 3, 1)` → diperbesar ke `128×128`.
- Keluaran: `3` logit sigmoid (`KodekBiner(["kipas", "pompa", "lampu"])`), didekode ke kode `0–7` untuk `src.common.evaluate`.

## Alasan optimizer & penyesuaian pralatih
- AdamW (`lr=5e-4`, `weight_decay=1e-4`) + `CosineAnnealingLR` selama 10 epoch (`src.tim.latih`).
- Momentum `BatchNorm2d` diubah dari `0.01` menjadi `0.1` agar statistik berjalan cepat menyesuaikan data meja (mencegah selisih jauh antara mode train dan eval).

## Pencarian hyperparameter & hasil
| Konfigurasi | Epoch | LR | Batch | Ukuran | Val F1 (simulasi) | Catatan |
|---|---|---|---|---|---|---|
| awal | 10 | 5e-4 | 32 | 128 | 1.0000 | Uji data simulasi (1.520.970 parameter, latensi 9,94 ms, durasi 64,0 s) |
