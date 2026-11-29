# Catatan Sesi — Tim 18: Status Alat (Kipas, Pompa, Lampu) dari Citra

## 1. Sesi yang Dipakai

| Butir | Isi |
|---|---|
| **ID sesi** | `sesi-20261117-111347` |
| **Tanggal rekam** | 17 November 2026, pukul 11:13 – 11:32 WIB |
| **`data_hash`** | `a44354239162df3006c8b433520854ef` |
| **Berkas manifest** | `data/MANIFEST.json` (2.216 berkas terdaftar + SHA-256) |
| **Laporan mutu lengkap** | `reports/mutu-data.md` (dibangkitkan oleh `python -m src.protokol.mutu`) |

---

## 2. Ringkasan Pemeriksaan Jumlah Kondisi

| Pemeriksaan | Hasil | Harapan |
|---|---|---|
| **Jumlah kondisi total** | **144** | 144 (3 blok × 8 kombinasi alat × 6 ulangan) |
| Blok cahaya ruang | 3 | 3 |
| Bingkai per kondisi (min / median / maks) | 11 / 12 / 13 | 12 (6 s ÷ 0,5 s/bingkai) |
| Log berakhir "Selesai" | ✅ ya | ya |
| Berkas bermasalah (hash tidak cocok) | 0 | 0 |
| Wi-Fi ESP32 putus | 5 kali | 0 |
| **Kondisi yang dikeluarkan** | **28** | 0 (selisih tercatat di bawah) |
| **Kondisi valid yang dipakai** | **116** | — |

> ✅ Jumlah kondisi total sesuai rencana (144 kondisi). Selisih 28 yang dikeluarkan tercatat secara rinci di Bagian 4.

---

## 3. Ringkasan Pemeriksaan Nilai Lux per Blok Cahaya Ruang

| Blok cahaya ruang | Perintah lampu `0` (fisik: **menyala**) | Perintah lampu `255` (fisik: **mati**) |
|---|---|---|
| Jendela / tirai terbuka | **231,2 lux** | **60,8 lux** |
| Lampu ruang mati | **231,7 lux** | **60,8 lux** |
| Lampu ruang menyala | **231,7 lux** | **61,7 lux** |

**Temuan:** Perbedaan lux antar-blok cahaya ruang **kecil** (< 1 lux), karena sensor BH1750 mengukur cahaya yang didominasi oleh **lampu meja** (perintah lampu), bukan kondisi ruangan. Perbedaan utama yang terbaca adalah antara perintah lampu `0` (fisik menyala, ~231 lux) dan `255` (fisik mati, ~61 lux). Faktor ketahanan "cahaya ruang" di sesi ini hanya menunjukkan variasi kecil; ini sudah dicatat sebagai keterbatasan data.

**Perintah lampu tercatat terbalik (salah program):** Lux ~231 saat perintah `0` dan ~61 saat `255` membuktikan perintah lampu tercatat terbalik di perekam. Dikoreksi saat membaca data via `sesi.koreksi_lampu()`.

---

## 4. Kondisi yang Dikeluarkan Beserta Alasan

**Total kondisi dikeluarkan: 28 dari 144** (19,4%).

### Alasan: Ketidaksesuaian keadaan alat vs. perintah (akibat Wi-Fi ESP32 putus 5 kali)

Ketika koneksi Wi-Fi terputus, perintah penggantian keadaan alat tidak tersampaikan ke ESP32, sehingga keadaan alat menurut `aktuator.csv` tidak sesuai dengan perintah skrip. Kondisi-kondisi tersebut dikeluarkan untuk menjaga kebenaran label.

**Per alat yang tidak cocok:**

| Alat | Kondisi tidak cocok |
|---|---|
| Kipas | 15 |
| Pompa | 17 |
| Lampu | 15 |

> *Satu kondisi bisa tidak cocok di lebih dari satu alat; total 28 kondisi unik dikeluarkan.*

**Per blok cahaya ruang:**

| Blok cahaya ruang | Kondisi dikeluarkan |
|---|---|
| Jendela / tirai terbuka | 13 |
| Lampu ruang mati | 14 |
| Lampu ruang menyala | 1 |
| **Total** | **28** |

---

## 5. Verifikasi `data_hash` — Semua Anggota Memakai Hash yang Sama

```
data_hash = a44354239162df3006c8b433520854ef
```

Hash ini dihitung dari `data/MANIFEST.json` yang berisi daftar 2.216 berkas beserta SHA-256 masing-masing, dikombinasikan dengan `split:2026` (seed pemisahan data).

**Cara memverifikasi (jalankan di root `sprint-1/`):**

```bash
python -c "from src.common import manifest, split; print(manifest.data_hash(f'split:{split.SEED_SPLIT}'.encode()))"
```

Hasil harus: `a44354239162df3006c8b433520854ef`

**Semua anggota tim** yang menggunakan arsip sesi yang sama (`tim18_sesi-20261117-111347`) akan mendapatkan `data_hash` yang identik karena:
1. `data/MANIFEST.json` memuat daftar berkas + SHA-256 yang deterministik.
2. Hash akhir dihitung oleh `src.common.manifest.data_hash()` dari MD5 atas daftar tersebut.

| NIM | Jalur | `data_hash` |
|---|---|---|
| 123450054 | CNN | `a44354239162df3006c8b433520854ef` |
| 123450004 | TL | `a44354239162df3006c8b433520854ef` |
| 123450016 | RNN | `a44354239162df3006c8b433520854ef` |
| 123450109 | Transformer | `a44354239162df3006c8b433520854ef` |
| 123450123 | AE | `a44354239162df3006c8b433520854ef` |

---

## 6. Referensi

- Laporan mutu lengkap: [`reports/mutu-data.md`](../reports/mutu-data.md)
- Pemeriksaan mutu (JSON): [`reports/mutu.json`](../reports/mutu.json)
- Manifest data: [`data/MANIFEST.json`](MANIFEST.json)
