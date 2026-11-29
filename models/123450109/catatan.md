# Catatan model 123450109 (Jalur Transformer: ViT kecil)

## Masukan & Keluaran
- Masukan: `[N, 12, 96, 96]` dipecah menjadi tambalan (patch) `8×8` (`144` token), diproyeksikan ke `d=96`, diproses `4` lapis encoder (`4` kepala, FFN `192`).
- Keluaran: `3` logit sigmoid (`KodekBiner(["kipas", "pompa", "lampu"])`), didekode ke kode `0–7` untuk `src.common.evaluate`.

## Alasan optimizer & regularisasi
- AdamW (`lr=1e-3`, `weight_decay=5e-2`) + `CosineAnnealingLR` selama 40 epoch (`src.tim.latih`), serta `dropout=0.1` dan `norm_first=True`.

## Pencarian hyperparameter & hasil
| Konfigurasi | Epoch | LR | Batch | Patch | Val F1 (simulasi) | Catatan |
|---|---|---|---|---|---|---|
| awal | 40 | 1e-3 | 32 | 8 | 1.0000 | Uji data simulasi (398.211 parameter, latensi 1,97 ms, durasi 210,9 s) |
