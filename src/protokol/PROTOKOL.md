# Protokol evaluasi tim — Tim 18: Status alat (kipas, pompa, lampu) dari citra

| Butir | Isi |
|---|---|
| Kasus | Mengenali dari kamera meja apakah kipas, pompa, dan lampu sedang menyala |
| Sumber dataset | Sesi meja `sesi-20261117-111347` (17 Nov 2026, 2026-11-17 11:13–2026-11-17 11:32), arsip dari kartu *Data meja*; berkas + sha256 di `data/MANIFEST.json` |
| Jenis tugas (`TUGAS`) | klasifikasi multi-label 3 alat; ke penilai starter sebagai kode 0–7 (kipas·4 + pompa·2 + lampu) |
| Label | kipas dan pompa = perintah skrip; **lampu = keadaan fisik = kebalikan perintah** (perintah tercatat terbalik, lihat di bawah) |
| Masukan | 4 bingkai berurutan (selang 0,5 s) di dalam kondisi, detik pertama dibuang, bergeser 2 bingkai; tiap bingkai dipotong ke wilayah alat (lampu, kipas, wadah air) lalu RGB 96 × 96 → `[12, 96, 96]` |
| Penyimpangan dari rencana | Rencana menulis 224 × 224; dipakai potongan wilayah alat 96 × 96 (anggaran CPU; dinding dan meja depan tidak membawa informasi status). TL memperbesar ke 128 |
| Kondisi dikeluarkan | 28 kondisi yang keadaan alatnya menurut ESP32 berbeda dari perintah (kipas 15, pompa 17, lampu 15; Wi-Fi ESP32 putus 5 kali) |
| Satuan pemisahan | **Blok cahaya ruang**: uji = blok 1-2 ("jendela/tirai terbuka", `split.indeks` seed 2026); latih + validasi = lampu ruang mati dan lampu ruang menyala; validasi = ulangan 1, 2 dari 6 |
| Ukuran latih / validasi / uji | 229 / 91 / 140 contoh (4 bingkai) |
| Kepala model | 3 keluaran sigmoid + binary cross-entropy (`KodekBiner`); epoch terbaik dipilih dengan F1 rata-rata 3 alat |
| Metrik utama | F1 per alat dan rata-ratanya; ketepatan utuh (ketiga alat benar); per cahaya ruang |
| Praproses | normalisasi per kanal dari data latih saja |
| Anggaran komputasi | ≤ 20 menit CPU laptop per jalur per seed |
| Evaluasi data uji | Tetap tertutup selama eksperimen Sprint 2; dibuka **sekali** di akhir sprint memakai `--final` |
| `data_hash` | `a44354239162df3006c8b433520854ef` |

## Lampu: perintah atau keadaan fisik?

Lux BH1750 median 60,8 saat lampu diperintah menyala dan 231,7 saat
diperintah mati, di ketiga keadaan ruang. Bingkai kamera menunjukkan hal yang sama: bohlam menyala saat perintah 0.
Perintah lampu tercatat terbalik (salah program). Kamera melihat bohlam, jadi label yang jujur untuk tugas "status alat
dari citra" adalah keadaan fisik: `sesi.koreksi_lampu` membalik kolom lampu saat dibaca bila lux menunjukkannya. Memakai perintah sebagai label akan memberi F1 lampu yang
sama tingginya (kebalikannya sempurna), tetapi model yang dipasang di purwarupa akan melaporkan kebalikan dari yang
dilihat orang.

## Mengapa blok cahaya sebagai satuan uji

Cahaya ruang adalah faktor ketahanan di rencana tim. Uji pada keadaan ruang yang tidak pernah dilihat saat latih
menjawab pertanyaan itu langsung. Catatan: lux sensor hampir sama di ketiga keadaan ruang (lihat
`reports/mutu-data.md`), jadi "ketahanan terhadap cahaya ruang" di sesi ini diuji pada perbedaan yang kecil.
