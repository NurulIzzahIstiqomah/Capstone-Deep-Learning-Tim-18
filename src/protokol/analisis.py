"""Analisis validasi → reports/kesalahan.md + reports/kesalahan.json

    python -m src.protokol.analisis

Per model: F1 per alat (kipas, pompa, lampu), ketepatan utuh (ketiga alat benar), dan F1 rata-rata per cahaya ruang.
Pembanding: penebak mayoritas per alat.
"""
from __future__ import annotations

import json

import numpy as np

from src.common import manifest
from src.protokol import data

NAMA = {
    "baseline": "baseline starter",
    "123450004": "TL (MobileNetV3)",
    "123450016": "RNN (CNN-GRU)",
    "123450054": "CNN",
    "123450109": "Transformer",
    "123450123": "AE",
    "contoh-cnn": "CNN",
    "contoh-tl": "TL",
    "contoh-rnn": "CNN-LSTM",
    "contoh-trf": "Transformer",
    "contoh-ae": "AE",
    "non-dl": "non-DL",
}


def _ringkas(y: np.ndarray, p: np.ndarray, cahaya: np.ndarray) -> dict:
    r = {"f1": data.KODEK.f1_per_kelas(y, p), "utuh": round(float((y == p).mean()), 3)}
    r["f1_rata"] = round(float(np.mean(list(r["f1"].values()))), 3)
    r["per_cahaya"] = {k: round(data.KODEK.skor(y[cahaya == k], p[cahaya == k]), 3) for k in sorted(set(cahaya.tolist()))}
    return r


def main() -> None:
    akar = manifest.AKAR
    b = data.bagian(); c = b["c"]; m = b["val"]
    y, cahaya = c["y"][m].astype(np.int64), c["cahaya"][m].astype(str)
    mayor = data.KODEK.gabung((data.KODEK.pisah(c["y"][b["latih"]]).mean(0) >= 0.5).astype(np.int64)[None].repeat(len(y), 0))
    hasil = {"penebak mayoritas": _ringkas(y, mayor, cahaya)}
    for d in sorted((akar / "results").iterdir()):
        if d.is_dir() and not d.name.endswith("_simulasi") and (d / "pred_val.npy").exists():
            p = np.load(d / "pred_val.npy").astype(np.int64).ravel()
            if len(p) == len(y):
                hasil[d.name] = _ringkas(y, p, cahaya)
    kol = list(hasil)
    baris = ["# Analisis validasi (seed 1)", "",
             f"Validasi = ulangan {b['ulangan_val']} di blok latih ({len(y)} contoh × 4 bingkai). Label lampu = keadaan fisik.", "",
             "| Ukuran | " + " | ".join(NAMA.get(k, k) for k in kol) + " |", "|---|" + "---|" * len(kol)]
    for a in data.ALAT:
        baris.append(f"| F1 {a} | " + " | ".join(f"{hasil[x]['f1'][a]:.2f}" for x in kol) + " |")
    baris.append("| **F1 rata-rata 3 alat** | " + " | ".join(f"**{hasil[x]['f1_rata']:.2f}**" for x in kol) + " |")
    baris.append("| ketepatan utuh (3 alat benar) | " + " | ".join(f"{hasil[x]['utuh']:.2f}" for x in kol) + " |")
    for k in hasil["penebak mayoritas"]["per_cahaya"]:
        baris.append(f"| F1 rata-rata · {k} | " + " | ".join(f"{hasil[x]['per_cahaya'][k]:.2f}" for x in kol) + " |")
    baris += ["", "F1 penebak mayoritas = 0 untuk alat yang mayoritasnya mati (tidak pernah menebak nyala)."]
    (akar / "reports" / "kesalahan.md").write_text("\n".join(baris) + "\n", encoding="utf-8")
    (akar / "reports" / "kesalahan.json").write_text(json.dumps(hasil, indent=2, ensure_ascii=False) + "\n", "utf-8")
    print(f"{len(hasil)} kolom → reports/kesalahan.md")


if __name__ == "__main__":
    main()
