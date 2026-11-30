# Catatan model 123450123 (Jalur AE: Autoencoder Konvolusional)

## Masukan & Keluaran
- Masukan: `[N, 12, 96, 96]` dikodekan ke ruang laten `32` kanal lalu direkonstruksi dengan MSE selama 25 epoch; setelah itu encoder dibekukan dan kepala klasifikasi (`Linear(32, 64) → ReLU → Dropout(0.2) → Linear(64, 3)`) dilatih selama 30 epoch.
- Keluaran: `3` logit sigmoid (`KodekBiner(["kipas", "pompa", "lampu"])`), didekode ke kode `0–7` untuk `src.common.evaluate`.

## Pencarian hyperparameter & hasil
| Konfigurasi | Epoch AE | Epoch Kepala | Laten | Val F1 (simulasi) | Catatan |
|---|---|---|---|---|---|
| awal | 25 | 30 | 32 | 0.8667 | Uji data simulasi (val_acc 0,625, 42.947 parameter, latensi 0,75 ms, durasi 79,3 s) |
