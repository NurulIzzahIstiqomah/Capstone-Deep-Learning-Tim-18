# Bukti Uji Pemotong Jendela dan `PROTOKOL.md` (Data Simulasi)

Dokumen ini adalah bukti pemenuhan kriteria selesai kartu **#4 — Pemotong jendela dan `PROTOKOL.md` dari data simulasi** (Tim 18).

## 1. Kesesuaian Aturan Protokol (`src/protokol/PROTOKOL.md` & `src/protokol/data.py`)
- **Buang 1 detik pertama setiap kondisi:** `BUANG_AWAL_S = 1.0`, lalu bingkai diambil dalam jendela **4 bingkai berurutan** (`N_BINGKAI = 4`, `LANGKAH_BINGKAI = 2`) dan dipotong ke wilayah alat (`POTONG = (0.02, 0.25, 0.85, 0.85)`, ukuran `96 × 96` RGB → `[12, 96, 96]`).
- **Pemisahan data uji per blok cahaya ruang:** `data.bagian()` memisahkan blok uji secara utuh menggunakan `split.indeks(len(blok), porsi_val=1/3)` (seed beku `2026`), dan `data.muat()` memanggil `pisah.periksa_tidak_bocor(...)` untuk memastikan tidak ada satuan yang muncul di latih/validasi dan uji sekaligus.
- **Normalisasi dari data latih saja:** `_Standar(X[b["latih"]])` menghitung rata-rata dan simpangan baku per kanal hanya dari `X_latih`, lalu diterapkan ke seluruh split.
- **Metrik utama:** `data.metrik_tim(...)` dan `src.protokol.analisis` melaporkan F1 per alat (`kipas`, `pompa`, `lampu`), ketepatan utuh, dan F1 rata-rata per kondisi cahaya ruang.

## 2. Hasil Uji Pemuat `src.protokol.data.muat()` pada Data Simulasi
Diperiksa pada sesi simulasi (`144` kondisi = `3` blok cahaya × `8` kombinasi alat × `6` ulangan; `2.206` bingkai):

```text
Simulasi selesai: 144 kondisi, 2206 bingkai
Xtr=(256, 12, 96, 96), ytr=(256,), kelas=[0, 1, 2, 3, 4, 5, 6, 7]
Xva=(128, 12, 96, 96), yva=(128,)
Xte=(192, 12, 96, 96), yte=(192,)
blok_latih_val=[11, 13], blok_uji=[12], ulangan_val=[1, 2]
irisan_satuan_latih_val_vs_uji=[]
normalisasi_latih_mean=0.0000, std=1.0000
```

- `muat()` mengembalikan `(X_train, y_train, X_val, y_val, X_test, y_test)` lengkap dengan ke-8 kelas (`0..7`).
- Irisan `satuan` antara latih+validasi (`[11, 13]`) dan uji (`[12]`) adalah **kosong (`[]`)** — `pisah.periksa_tidak_bocor` lulus tanpa galat.
- Data latih ternormalisasi (`mean = 0.0000`, `std = 1.0000`).

## 3. Hasil Pengujian Otomatis (`pytest`)
- `python -m pytest -q`: **`7 passed`** (termasuk `test_pisah_per_satuan_tidak_bocor` di `tests/test_inti.py`, serta `test_kodek_biner_bolak_balik`, `test_lampu_fisik_kebalikan_perintah`, `test_data_meja_blok_uji_terpisah`, dan `test_label_acak_tidak_lebih_baik_dari_tebakan` di `tests/test_t18.py`).

## 4. Tautan Pull Request Protokol
- PR `src/protokol/PROTOKOL.md` ke pembimbing: `<tempel URL Pull Request repo tim Anda di sini>`
