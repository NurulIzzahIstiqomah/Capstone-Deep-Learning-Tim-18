# Catatan Pembanding Non-DL (Histogram Warna + HOG + Random Forest)

**Hasil Data Primer (seed 1, validasi `n_val = 91`, `data_hash = a44354239162df3006c8b433520854ef`):**
- **F1 per alat:** kipas `0,9412`, pompa `0,8980`, lampu `1,0000`
- **F1 rata-rata 3 alat (`val_f1_alat`):** `0,9464`
- **Ketepatan utuh (`val_acc`):** `0,8571`
- **Macro F1 (kode 0–7):** `0,8576`
- **Durasi:** `1,8 s` (CPU laptop)

Sebagai pembanding batas bawah starter (`src.common.baseline` → `results/baseline/metrics.json`):
- `val_acc`: `0,2198`, `val_macro_f1`: `0,1002` (`2,3 s`).

## Fitur dan Pelatihan
- 88 fitur per contoh (sebelum normalisasi):
  1. Histogram warna RGB (8 bin × 3 kanal, bingkai terakhir): 24 fitur
  2. Kisi kecerahan rata-rata 4 × 4 (rata-rata 4 bingkai): 16 fitur
  3. HOG sederhana (8 bin orientasi, sel 2 × 2 pada citra abu-abu rata-rata): 32 fitur
  4. Gerak antarbingkai per kisi 4 × 4: 16 fitur
- Klasifier: `RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=seed)` multi-keluaran (`kipas`, `pompa`, `lampu`).
