# Mutu data sesi sesi-20261117-111347

Dibangkitkan `python -m src.protokol.mutu`; angka mentah di `reports/mutu.json`.

## Kelengkapan

| Pemeriksaan | Hasil | Harapan |
|---|---|---|
| Jumlah kondisi | 144 | 144 |
| Blok | 3 | 3 |
| Bingkai per kondisi (min / median / maks) | 11 / 12 / 13 | 12 (6 s ÷ 0,5 s) |
| Kondisi yang alatnya tidak sesuai perintah (dikeluarkan) | 28 | 0 |
| Wi-Fi ESP32 putus | 5 kali | 0 |
| Log berakhir 'Selesai' | ya | ya |
| Berkas cocok dengan manifest.json | semua | semua |

## Lux (BH1750) per cahaya ruang dan perintah lampu (median per kondisi)

| Keadaan | lux |
|---|---|
| jendela/tirai terbuka · perintah lampu 0 | 231.2 |
| jendela/tirai terbuka · perintah lampu 255 | 60.8 |
| lampu ruang mati · perintah lampu 0 | 231.7 |
| lampu ruang mati · perintah lampu 255 | 60.8 |
| lampu ruang menyala · perintah lampu 0 | 231.7 |
| lampu ruang menyala · perintah lampu 255 | 61.7 |

## Yang dilihat kamera (contoh yang dipakai; label lampu = keadaan fisik)

| Alat | kecerahan mati / nyala | gerak mati / nyala |
|---|---|---|
| kipas | 162.9 / 146.0 | 0.56 / 0.57 |
| pompa | 164.0 / 144.1 | 0.525 / 0.588 |
| lampu | 142.4 / 166.6 | 0.581 / 0.556 |

## Temuan

- Lux TURUN saat lampu diperintah menyala (median 60.8 vs 231.7 lux), padahal ESP32 melaporkan lampu mengikuti perintah: perintah lampu tercatat terbalik (salah program). Kamera melihat lampu fisik, jadi label lampu dikoreksi saat dibaca (`sesi.koreksi_lampu`).
- 28 kondisi dikeluarkan karena keadaan alat menurut ESP32 berbeda dari perintah (per alat: kipas 15, pompa 17, lampu 15); per cahaya ruang: jendela/tirai terbuka 13, lampu ruang mati 14, lampu ruang menyala 1. Sambungan Wi-Fi ESP32 putus 5 kali selama sesi.
- Gerak antarbingkai (rata-rata |beda|, skala 0–255): kipas mati 0.56 vs nyala 0.57; pompa mati 0.525 vs nyala 0.588. Hampir sama: kipas berputar jauh lebih cepat dari 2 bingkai per detik, jadi kipas menyala tampak sebagai bilah kabur di SATU bingkai, bukan gerak antarbingkai; urutan bingkai tidak menjamin keuntungan untuk jalur RNN.
