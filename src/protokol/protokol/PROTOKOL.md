# Protokol evaluasi tim — Tim 18: Status alat (kipas, pompa, lampu) dari citra

| Butir | Isi |
|---|---|
| Status Sprint 2 | **L1 — Protokol dibekukan untuk Sprint 2** (DoD A penuh pada data sesi yang sama + purwarupa B-min; tanpa pengambilan data ulang) |
| Kasus | Mengenali dari kamera meja apakah kipas, pompa, dan lampu sedang menyala |
| Sumber dataset | Sesi meja `sesi-20261117-111347` (17 Nov 2026, 2026-11-17 11:13–2026-11-17 11:32), arsip dari kartu *Data meja*; berkas + sha256 di `data/MANIFEST.json` (2.216 berkas) |
| Jenis tugas (`TUGAS`) | Klasifikasi multi-label 3 alat; ke penilai starter sebagai kode 0–7 (`kipas·4 + pompa·2 + lampu`) |
| Label | `kipas` dan `pompa` = perintah skrip; **`lampu` = keadaan fisik = kebalikan perintah** (perintah tercatat terbalik, lihat bagian di bawah) |
| Masukan | 4 bingkai berurutan (selang 0,5 s) di dalam kondisi, 1 detik pertama dibuang, bergeser 2 bingkai; tiap bingkai dipotong ke wilayah alat (lampu, kipas, wadah air) lalu RGB 96 × 96 → `[12, 96, 96]` |
| Penyimpangan dari rencana | Rencana menulis 224 × 224; dipakai potongan wilayah alat 96 × 96 (anggaran CPU; dinding dan meja depan tidak membawa informasi status). Jalur TL memperbesar ke 128 × 128 |
| Kondisi dikeluarkan | 28 kondisi yang keadaan alatnya menurut `aktuator.csv` (ESP32) berbeda dari perintah (`kipas` 15, `pompa` 17, `lampu` 15; Wi-Fi ESP32 putus 5 kali) |
| Satuan pemisahan | **Blok cahaya ruang**: uji = blok 1-2 (`"jendela/tirai terbuka"`, `split.indeks` seed beku `2026`); latih + validasi = `"lampu ruang mati"` dan `"lampu ruang menyala"`; validasi = ulangan `[1, 2]` dari 6 |
| Ukuran latih / validasi / uji | `229 / 91 / 140` contoh (4 bingkai) |
| Kepala model | 3 keluaran sigmoid + binary cross-entropy (`KodekBiner`); epoch terbaik dipilih dengan F1 rata-rata 3 alat |
| Metrik utama | F1 per alat dan rata-ratanya (`val_f1_alat`); ketepatan utuh (`val_acc`, ketiga alat benar); F1 per kondisi cahaya ruang |
| Praproses | Normalisasi per kanal (`mean`, `std`) dihitung dari **data latih saja** |
| Anggaran komputasi | ≤ 20 menit CPU laptop per jalur per seed |
| Evaluasi data uji (`--final`) | **Tetap tertutup** selama eksperimen, ablation, dan 3 seed Sprint 2 (`n_test = 0`); dibuka **sekali** di akhir Sprint 2 |
| `data_hash` resmi repo Tim 18 | `a44354239162df3006c8b433520854ef` *(seragam di `data/MANIFEST.json` dan seluruh `results/*/metrics.json`; catatan kartu `7592935bf9592169ed6efcc148c1400a` berasal dari manifest versi arsip lama)* |

## Protokol Sprint 2 dan Perubahannya dari Sprint 1

1. **Dibekukan dari Sprint 1:** seluruh aturan pemuatan data (`src.protokol.data.muat`), pemotongan jendela (`N_BINGKAI = 4`, `LANGKAH_BINGKAI = 2`, `BUANG_AWAL_S = 1.0`, `POTONG = (0.02, 0.25, 0.85, 0.85)`, `UKURAN = 96`), normalisasi hanya dari data latih, pengeluaran 28 kondisi alat ≠ perintah, serta koreksi label lampu ke keadaan fisik (`sesi.koreksi_lampu`) **tidak diubah** agar seluruh hasil Sprint 2 sebanding dengan Sprint 1.
2. **Perubahan / Tambahan di Sprint 2:**
   - **Tiga seed wajib (`--seeds 1 2 3`):** konfigurasi akhir setiap jalur dijalankan pada 3 seed lalu diringkas rata-rata ± simpangan baku lewat `run_all.py`.
   - **Ablation ≥ 2 per jalur (termasuk ablation panjang jendela 1 vs 4 bingkai):** bila eksperimen ablation mengubah masukan (misalnya hanya 1 bingkai terakhir `[3, 96, 96]` atau resolusi/arsitektur), perubahannya dicatat secara eksplisit di `catatan.md` jalur dan laporan tim tanpa mengubah kontrak default `data.muat()` untuk model lain.
   - **Blok uji tetap terkunci:** blok `"jendela/tirai terbuka"` (140 contoh) tidak disentuh selama tuning/ablation (`--final` belum dijalankan).

## Lampu: Perintah atau Keadaan Fisik? (Arah Koreksi dari Lux & Kamera)

Lux BH1750 memiliki median **`60,8`** saat lampu diperintah menyala (`255`) dan **`231,7`** saat diperintah mati (`0`) di ketiga blok cahaya ruang (`231,2 vs 60,8` pada jendela terbuka; `231,7 vs 60,8` pada lampu ruang mati; `231,7 vs 61,7` pada lampu ruang menyala). Pemeriksaan visual langsung pada bingkai kamera mengonfirmasi hal yang sama: pada `f000029.jpg` (perintah `0`, lux `237,5`) bohlam tampak **menyala**, sedangkan pada `f000043.jpg` (perintah `255`, lux `55,8`) bohlam **mati**.

Perintah lampu tercatat terbalik akibat salah program pada perekam. Karena tugasnya mengenali status alat dari citra kamera, label yang jujur adalah **keadaan fisik**: `sesi.koreksi_lampu` membalik kolom `lampu` secara otomatis saat pembacaan apabila data lux menunjukkan kondisi terbalik tersebut.

## Mengapa Blok Cahaya Sebagai Satuan Uji & Batas Data Sprint 1–2

- **Satuan uji anti-bocor:** memisahkan 1 blok cahaya ruang utuh sebagai set uji menjawab ketahanan terhadap kondisi pencahayaan baru tanpa kebocoran ulangan antar-split (`latih+val` vs `uji` dan `latih` vs `val` dipisahkan per `(blok, ulangan)` sehingga tidak ada irisan satuan).
- **Batas data yang dicatat untuk DoD:**
  1. Ukuran validasi kecil (`n_val = 91` contoh dari 2 ulangan pada 2 blok), sehingga variasi 1 contoh memengaruhi ~1,1% akurasi.
  2. Lux sensor hampir sama di ketiga blok cahaya ruang (`reports/mutu-data.md`), sehingga perbedaan pencahayaan ruangan di sesi ini relatif kecil.
  3. Gerak antarbingkai kipas hampir identik (`0,56` mati vs `0,57` nyala pada 2 fps), sehingga kipas dikenali dari **bilah kabur dalam satu bingkai** dan urutan 4 bingkai diduga tidak memberi keuntungan tambahan (akan diuji langsung lewat ablation 1 vs 4 bingkai).
