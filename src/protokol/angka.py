"""Kumpulkan angka laporan → reports/angka.json.

    python -m src.protokol.angka
"""
from __future__ import annotations

import json

from src.common import manifest, split
from src.protokol import data

KODE = {"baseline": "BASE", "contoh-cnn": "CNN", "contoh-tl": "TL", "contoh-rnn": "RNN", "contoh-trf": "TRF",
        "contoh-ae": "AE", "non-dl": "NONDL"}


def _f(x, d: int = 2) -> str:
    return "—" if x is None else f"{x:.{d}f}".replace(".", ",")


def main() -> None:
    akar = manifest.AKAR
    a: dict = {}
    mutu = json.loads((akar / "reports" / "mutu.json").read_text("utf-8"))
    for k, v in mutu.items():
        if not isinstance(v, (dict, list)):
            a[f"MUTU_{k}"] = str(v).replace(".", ",") if isinstance(v, float) else v
    a["MUTU_tak_cocok"] = ", ".join(f"{k} {v}" for k, v in mutu["tak_cocok_per_alat"].items())
    a["GERAK_KIPAS"] = " / ".join(_f(v, 3) for v in mutu["gerak_kipas"])
    a["GERAK_POMPA"] = " / ".join(_f(v, 3) for v in mutu["gerak_pompa"])
    a["KECERAHAN_LAMPU"] = " / ".join(_f(v, 1) for v in mutu["kecerahan_lampu"])
    b = data.bagian(); c = b["c"]
    a["BLOK_UJI"] = ", ".join(f"{s // 10}-{s % 10}" for s in b["blok"]["uji"])
    a["CAHAYA_UJI"] = str(c["cahaya"][b["uji"]][0])
    a["CAHAYA_LATIH"] = " dan ".join(sorted(set(c["cahaya"][~b["uji"]].astype(str).tolist())))
    a["ULANGAN_VAL"] = ", ".join(map(str, b["ulangan_val"]))
    for n in ("latih", "val", "uji"):
        a[f"N_{n.upper()}"] = int(b[n].sum())
    a["SEED_SPLIT"] = split.SEED_SPLIT
    kes = json.loads((akar / "reports" / "kesalahan.json").read_text("utf-8")) if (akar / "reports" / "kesalahan.json").exists() else {}
    for nama, r in kes.items():
        k = "MAYOR" if nama == "penebak mayoritas" else KODE.get(nama, nama.upper())
        a[f"{k}_F1"] = _f(r["f1_rata"]); a[f"{k}_UTUH"] = _f(r["utuh"])
        for al in data.ALAT:
            a[f"{k}_F1_{al.upper()}"] = _f(r["f1"][al])
    for d in sorted((akar / "results").iterdir()):
        if not (d / "metrics.json").exists():
            continue
        m = json.loads((d / "metrics.json").read_text("utf-8"))
        t = json.loads((d / "tambahan.json").read_text("utf-8")) if (d / "tambahan.json").exists() else {}
        k = KODE.get(d.name, d.name.upper())
        a[f"{k}_ACC"] = _f(m["metrik"]["val_acc"]); a[f"{k}_MF1"] = _f(m["metrik"]["val_macro_f1"])
        a[f"{k}_DURASI"] = f"{m.get('durasi_detik', 0):.0f}"
        a["DATA_HASH"] = m["data_hash"]
        if "parameter" in t:
            a[f"{k}_PARAM"] = f"{t['parameter']:,}".replace(",", ".")
    (akar / "reports" / "angka.json").write_text(json.dumps(a, indent=2, ensure_ascii=False) + "\n", "utf-8")
    print(f"{len(a)} angka → reports/angka.json")


if __name__ == "__main__":
    main()
