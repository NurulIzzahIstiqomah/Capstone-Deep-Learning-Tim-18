"""Pemeriksaan mutu data sesi tim 18 → reports/mutu-data.md + reports/mutu.json

    python -m src.protokol.mutu

Umum: kelengkapan (144 = 3 blok × 8 kombinasi alat × 6 ulangan), keutuhan berkas, bingkai per kondisi, sambungan
Wi-Fi ESP32. Khusus tim 18: apakah keadaan alat menurut ESP32 sama dengan perintah, apakah lampu meja sungguh
menerangi (lux BH1750 per perintah lampu), dan apakah kamera melihat gerak kipas/pompa.
"""
from __future__ import annotations

import bisect
import json
from collections import Counter, defaultdict
from statistics import median

import numpy as np

from src.common import manifest
from src.protokol import citra, data, sesi


def main() -> None:
    folder = data.FOLDER
    label = sesi.baca_label(folder)
    log = (folder / "log.txt").read_text(encoding="utf-8").strip().splitlines()
    h: dict = {}
    temuan: list[str] = []
    kam = citra.Kamera(folder)
    per_kondisi = [len(kam.bingkai(b["t_mulai_host"], b["t_selesai_host"])) for b in label]
    h.update(n_kondisi=len(label), n_blok=len({(b["ulangan_blok"], b["blok"]) for b in label}),
             bingkai_per_kondisi=[min(per_kondisi), int(median(per_kondisi)), max(per_kondisi)],
             log_selesai=log[-1].split("  ", 1)[-1].startswith("Selesai"),
             mulai=label[0]["mulai_iso"][:16].replace("T", " "), selesai=log[-1][:16].replace("T", " "),
             berkas_bermasalah=len(sesi.periksa_manifest(folder)),
             wifi_putus=sum("Wi-Fi ke ESP32 putus" in r for r in log))
    # keadaan alat menurut ESP32 vs perintah, per alat (satu kondisi bisa tidak cocok di lebih dari satu alat)
    per = defaultdict(list)
    for r in sesi.baca_csv(folder, "aktuator.csv"):
        per[r["nama"]].append((float(r["t_host"]), float(r["nilai"])))
    tak_cocok = Counter()
    for b in label:
        for a in data.ALAT:
            waktu = [t for t, _ in per[a]]
            for off in data.CEK_AKTUATOR_S:
                i = bisect.bisect_right(waktu, b["t_mulai_host"] + off) - 1
                if i < 0 or (per[a][i][1] > 0) != (float(b[a]) > 0):
                    tak_cocok[a] += 1
                    break
    buang = data.kondisi_dibuang(label)
    blok_buang = Counter(next(b["cahaya_ruang"] for b in label if int(b["no"]) == no) for no in buang)
    h["tak_cocok_per_alat"] = {a: tak_cocok[a] for a in data.ALAT}
    h["n_dibuang"] = len(buang)
    h["dibuang_per_cahaya"] = dict(sorted(blok_buang.items()))
    # lux per perintah lampu dan cahaya ruang (kolom lux di label.csv = BH1750 saat kondisi)
    lux = defaultdict(list)
    for b in label:
        if b.get("lux") not in (None, ""):
            lux[(b["cahaya_ruang"], int(float(b["lampu"])))].append(float(b["lux"]))
    h["lux"] = {f"{k[0]} | perintah lampu {k[1]}": round(median(v), 1) for k, v in sorted(lux.items())}
    lux_on = median([x for (c, l), v in lux.items() if l == 255 for x in v])
    lux_off = median([x for (c, l), v in lux.items() if l == 0 for x in v])
    h["lux_perintah_255"], h["lux_perintah_0"] = round(lux_on, 1), round(lux_off, 1)
    # kamera: kecerahan per lampu fisik, gerak per kipas dan per pompa
    c = data.contoh()
    Y = data.KODEK.pisah(c["y"])
    F = c["X"].reshape(len(c["X"]), data.N_BINGKAI, 3, data.UKURAN, data.UKURAN)
    kecerahan = F.mean(axis=(1, 2, 3, 4)) * 255
    gerak = np.abs(np.diff(F.mean(axis=2), axis=1)).mean(axis=(1, 2, 3)) * 255
    for j, a in enumerate(data.ALAT):
        h[f"kecerahan_{a}"] = [round(float(np.median(kecerahan[Y[:, j] == v])), 1) for v in (0, 1)]
        h[f"gerak_{a}"] = [round(float(np.median(gerak[Y[:, j] == v])), 3) for v in (0, 1)]
    h["n_contoh"] = int(len(c["y"]))
    if lux_on < lux_off:
        temuan.append(f"Lux TURUN saat lampu diperintah menyala (median {h['lux_perintah_255']} vs {h['lux_perintah_0']} lux), "
                      "padahal ESP32 melaporkan lampu mengikuti perintah: perintah lampu tercatat terbalik (salah program). "
                      "Kamera melihat lampu fisik, jadi label lampu dikoreksi saat dibaca (`sesi.koreksi_lampu`).")
    if h["n_dibuang"]:
        temuan.append(f"{h['n_dibuang']} kondisi dikeluarkan karena keadaan alat menurut ESP32 berbeda dari perintah "
                      f"(per alat: {', '.join(f'{a} {n}' for a, n in h['tak_cocok_per_alat'].items())}); "
                      f"per cahaya ruang: {', '.join(f'{k} {v}' for k, v in h['dibuang_per_cahaya'].items())}. "
                      f"Sambungan Wi-Fi ESP32 putus {h['wifi_putus']} kali selama sesi.")
    g = h["gerak_kipas"]
    temuan.append(f"Gerak antarbingkai (rata-rata |beda|, skala 0–255): kipas mati {g[0]} vs nyala {g[1]}; pompa mati "
                  f"{h['gerak_pompa'][0]} vs nyala {h['gerak_pompa'][1]}. Hampir sama: kipas berputar jauh lebih cepat dari 2 "
                  "bingkai per detik, jadi kipas menyala tampak sebagai bilah kabur di SATU bingkai, bukan gerak antarbingkai; "
                  "urutan bingkai tidak menjamin keuntungan untuk jalur RNN.")
    (manifest.AKAR / "reports").mkdir(exist_ok=True)
    (manifest.AKAR / "reports" / "mutu.json").write_text(json.dumps(h, indent=2, ensure_ascii=False) + "\n", "utf-8")
    baris = [
        f"# Mutu data sesi {data.SESI}", "", "Dibangkitkan `python -m src.protokol.mutu`; angka mentah di `reports/mutu.json`.", "",
        "## Kelengkapan", "", "| Pemeriksaan | Hasil | Harapan |", "|---|---|---|",
        f"| Jumlah kondisi | {h['n_kondisi']} | 144 |", f"| Blok | {h['n_blok']} | 3 |",
        f"| Bingkai per kondisi (min / median / maks) | {' / '.join(map(str, h['bingkai_per_kondisi']))} | 12 (6 s ÷ 0,5 s) |",
        f"| Kondisi yang alatnya tidak sesuai perintah (dikeluarkan) | {h['n_dibuang']} | 0 |",
        f"| Wi-Fi ESP32 putus | {h['wifi_putus']} kali | 0 |",
        f"| Log berakhir 'Selesai' | {'ya' if h['log_selesai'] else 'TIDAK'} | ya |",
        f"| Berkas cocok dengan manifest.json | {'semua' if not h['berkas_bermasalah'] else h['berkas_bermasalah']} | semua |",
        "", "## Lux (BH1750) per cahaya ruang dan perintah lampu (median per kondisi)", "",
        "| Keadaan | lux |", "|---|---|", *[f"| {k.replace(' | ', ' · ')} | {v} |" for k, v in h["lux"].items()],
        "", "## Yang dilihat kamera (contoh yang dipakai; label lampu = keadaan fisik)", "",
        "| Alat | kecerahan mati / nyala | gerak mati / nyala |", "|---|---|---|",
        *[f"| {a} | {h[f'kecerahan_{a}'][0]} / {h[f'kecerahan_{a}'][1]} | {h[f'gerak_{a}'][0]} / {h[f'gerak_{a}'][1]} |"
          for a in data.ALAT],
        "", "## Temuan", "", *(f"- {t}" for t in temuan), "",
    ]
    (manifest.AKAR / "reports" / "mutu-data.md").write_text("\n".join(baris), encoding="utf-8")
    print(json.dumps(h, ensure_ascii=False)[:600])


if __name__ == "__main__":
    main()
