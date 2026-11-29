# Protokol evaluasi tim — Tim 18: Status alat (kipas, pompa, lampu) dari citra

| Butir | Isi |
|---|---|
| Kasus | Mengenali dari kamera meja apakah kipas, pompa, dan lampu sedang menyala |
| Sumber dataset (tahap ini) | **Data simulasi** sesuai skema `rencana.yaml` (144 kondisi = 3 blok cahaya ruang × 8 kombinasi alat × 6 ulangan; 2.206 bingkai JPEG 320×180). Akan diganti dengan sesi data primer meja setelah pengambilan data |
| Jenis tugas (`TUGAS`) | Klasifikasi multi-label 3 alat; ke penilai starter sebagai kode 0–7 (`kipas·4 + pompa·2 + lampu`) |
| Label | Status biner (`0`/`1`) untuk `kipas`, `pompa`, dan `lampu` dari `label.csv` / `aktuator.csv` |
| Masukan | 4 bingkai berurutan (selang 0,5 s) di dalam kondisi, 1 detik pertama dibuang (`BUANG_AWAL_S = 1.0`), bergeser 2 bingkai (`LANGKAH_BINGKAI = 2`); tiap bingkai dipotong ke wilayah alat (`POTONG = (0.02, 0.25, 0.85, 0.85)`) lalu RGB 96 × 96 → `[12, 96, 96]` |
| Penyimpangan dari rencana | Rencana menulis 224 × 224; dipakai potongan wilayah alat 96 × 96 (anggaran CPU; dinding dan meja depan tidak membawa informasi status). Jalur TL dapat memperbesar masukan ke 128 × 128 |
| Penanganan kondisi cacat | Kondisi dengan ketidaksesuaian perintah–keadaan aktuator dikeluarkan saat pemuatan sesi (pada data simulasi: 0 kondisi dikeluarkan) |
| Satuan pemisahan | **Blok cahaya ruang**: uji = 1 blok penuh (`split.indeks` seed beku `2026`); latih + validasi = 2 blok lainnya; validasi = ulangan 1, 2 dari 6 |
| Ukuran latih / validasi / uji | `256 / 128 / 192` contoh (4 bingkai) pada data simulasi |
| Kepala model | 3 keluaran sigmoid + binary cross-entropy (`KodekBiner`); epoch terbaik dipilih dengan F1 rata-rata 3 alat |
| Metrik utama | F1 per alat dan rata-ratanya; ketepatan utuh (ketiga alat benar); F1 rata-rata per cahaya ruang |
| Praproses | Normalisasi per kanal (`mean`, `std`) dihitung dari data latih saja |
| Anggaran komputasi | ≤ 20 menit CPU laptop per jalur per seed |
| Evaluasi data uji | Sekali, pada sprint terakhir (menggunakan bendera `--final`) |
| `data_hash` | Dihitung otomatis dari `data/MANIFEST.json` saat sesi data primer masuk |

## Mengapa pemotong jendela `[12, 96, 96]`?

1. **Informasi temporal untuk kipas:** kipas berputar memerlukan urutan beberapa bingkai (4 bingkai berurutan) agar pola buram/gerakan antar-bingkai tertangkap oleh model.
2. **Buang 1 detik pertama:** kondisi awal baru berubah saat pergantian skrip sehingga transisi awal dibuang sebelum jendela 4 bingkai dipotong.
3. **Potong wilayah alat 96 × 96:** membuang latar dinding dan bagian meja yang tidak relevan sehingga pelatihan pada CPU tetap di bawah anggaran waktu.

## Mengapa blok cahaya ruang sebagai satuan uji?

Cahaya ruang merupakan faktor ketahanan utama pada rencana tim. Memisahkan 1 blok cahaya ruang penuh sebagai set uji (dan tidak pernah terlihat saat pelatihan maupun validasi) memastikan evaluasi mengukur generalisasi terhadap kondisi pencahayaan baru tanpa kebocoran data antar-ulangan.
