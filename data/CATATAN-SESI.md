# Catatan Sesi — Tim 18

## Sesi yang Dipakai

| Butir | Isi |
|---|---|
| ID sesi | `sesi-20261117-111347` |
| Tanggal rekam | 17 November 2026, 11:13–11:32 |
| `data_hash` | `a44354239162df3006c8b433520854ef` |
| Berkas manifest | `data/MANIFEST.json` (2.216 berkas) |
| Laporan mutu | `reports/mutu-data.md` (dibangkitkan `python -m src.protokol.mutu`) |

## Kelengkapan Data

| Pemeriksaan | Hasil | Harapan |
|---|---|---|
| Jumlah kondisi | 144 | 144 (3 blok × 8 kombinasi alat × 6 ulangan) |
| Blok cahaya ruang | 3 | 3 |
| Bingkai per kondisi (min / median / maks) | 11 / 12 / 13 | 12 (6 s ÷ 0,5 s) |
| Kondisi yang alatnya tidak sesuai perintah | **28 dikeluarkan** | 0 |
| Wi-Fi ESP32 putus | 5 kali | 0 |
| Log berakhir 'Selesai' | ya | ya |
| Berkas cocok dengan `manifest.json` sesi | semua | semua |

## Kondisi yang Dikeluarkan (28)

28 dari 144 kondisi dikeluarkan karena keadaan alat menurut `aktuator.csv` berbeda dari perintah.
Diduga terjadi akibat perintah yang terkirim saat sambungan Wi-Fi ESP32 putus (5 kali selama sesi).

| Per alat | Jumlah |
|---|---|
| kipas | 15 |
| pompa | 17 |
| lampu | 15 |

| Per blok cahaya ruang | Jumlah |
|---|---|
| jendela/tirai terbuka | 13 |
| lampu ruang mati | 14 |
| lampu ruang menyala | 1 |

> Satu kondisi bisa tidak cocok di lebih dari satu alat; total 28 kondisi unik dibuang.

## Temuan Khusus

### 1. Perintah lampu tercatat terbalik
Lux BH1750 median **231,7** saat perintah lampu `0` dan **60,8** saat perintah `255`, di ketiga keadaan ruang.
Bingkai kamera menunjukkan bohlam menyala saat perintah `0`. Ini **salah program pada perekam/relai**, bukan kesalahan sensor.
Label lampu dikoreksi ke keadaan fisik saat dibaca (`sesi.koreksi_lampu`), dan arah koreksi diputuskan dari data lux.

### 2. Lux antar-blok cahaya ruang hampir sama
Meskipun faktor ketahanan didesain sebagai `cahaya_ruang` (tiga keadaan: lampu menyala, lampu mati, jendela terbuka),
nilai lux sensor BH1750 hampir tidak berbeda di ketiga blok (perbedaan ditentukan oleh **perintah lampu**, bukan keadaan ruang).
Artinya, pengujian "ketahanan terhadap cahaya ruang" di sesi ini dilakukan pada perbedaan yang kecil.

### 3. Gerak antarbingkai kipas hampir identik
Gerak rata-rata kipas mati: `0,56`; nyala: `0,57` (skala 0–255). Kipas berputar jauh lebih cepat dari 2 bingkai/detik,
sehingga yang terlihat hanyalah **bilah kabur di satu bingkai**, bukan gerak antarbingkai.
Urutan bingkai tidak menjamin keuntungan untuk jalur RNN.

## Semua Anggota Memakai `data_hash` yang Sama

```
a44354239162df3006c8b433520854ef
```

Dihitung dari `data/MANIFEST.json` + `split:2026` lewat `src.common.manifest.data_hash(b'split:2026')`.
Pastikan folder `data/sesi-20261117-111347/` diekstrak dari arsip yang sama, dan jalankan:

```bash
python -c "from src.common import manifest, split; print(manifest.data_hash(f'split:{split.SEED_SPLIT}'.encode()))"
```

Hasil harus `a44354239162df3006c8b433520854ef`.
