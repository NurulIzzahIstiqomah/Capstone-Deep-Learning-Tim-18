"""Pemuat data tim 18: status alat (kipas, pompa, lampu) dari urutan bingkai kamera (multi-label).

Kontrak starter: ``TUGAS`` dan ``muat() -> X_train, y_train, X_val, y_val, X_test, y_test``.

Keputusan protokol (rinciannya di PROTOKOL.md):
- Satu contoh = 4 bingkai berurutan (selang 0,5 s → 1,5 s) di dalam kondisi (detik pertama dibuang), bergeser 2 bingkai.
  Tiap bingkai dipotong ke wilayah alat (lampu, kipas, wadah air; dinding dan meja depan dibuang) lalu RGB 96 × 96,
  ditumpuk → X [N, 12, 96, 96]. Urutan bingkai disediakan untuk jalur yang memakai waktu (CNN-LSTM).
- Label = 3 label biner (kipas, pompa, lampu) dikodekan 0–7 (``KODEK = KodekBiner``); kepala model = 3 sigmoid.
- **Lampu = keadaan FISIK.** Perintah lampu sesi ini tercatat terbalik (salah program: lux ±61 saat perintah 255,
  ±231 saat 0; bingkai kamera menunjukkan bohlam menyala saat perintah 0). Dikoreksi saat dibaca oleh
  ``sesi.koreksi_lampu`` (arah diputuskan dari lux). Yang dilihat kamera adalah lampu fisik.
- Kondisi yang keadaan alatnya menurut ``aktuator.csv`` berbeda dari perintah dikeluarkan.
- Satuan pemisahan = blok cahaya ruang (3 blok): 1 blok uji (cahaya yang tidak pernah dilihat saat latih,
  ``split.indeks`` seed 2026), 2 blok latih + validasi; validasi = 2 dari 6 ulangan di blok latih.
- Normalisasi per kanal dari data latih.
"""
from __future__ import annotations

import bisect
import hashlib
import json
from collections import defaultdict

import numpy as np

from src.common import manifest, split
from src.protokol import citra, pisah, sesi
from src.protokol.kodek import KodekBiner

TUGAS = "klasifikasi"
ALAT = ["kipas", "pompa", "lampu"]
KODEK = KodekBiner(ALAT)
METRIK_TIM = ("val_f1_alat", "F1 per alat (rerata)")

SESI = "sesi-20261117-111347"
UKURAN = 96
POTONG = (0.02, 0.25, 0.85, 0.85)                # wilayah lampu, kipas, dan wadah air (pecahan lebar/tinggi)
N_BINGKAI = 4
LANGKAH_BINGKAI = 2
BUANG_AWAL_S = 1.0
CEK_AKTUATOR_S = (1.0, 3.0, 5.9)
VERSI_FITUR = "t18-urutan4-rgb96-potong-v1"

FOLDER = manifest.AKAR / "data" / SESI
CACHE = manifest.AKAR / "data" / "cache"


def metrik_tim(y: np.ndarray, p: np.ndarray, logit: np.ndarray | None = None) -> dict:
    rinci = KODEK.f1_per_kelas(y, p)
    return {"val_f1_alat": round(float(np.mean(list(rinci.values()))), 4), "val_f1_rinci": rinci}


def keadaan_fisik(b: dict) -> list[int]:
    """b dari ``sesi.koreksi_lampu``: kolom lampu sudah keadaan fisik."""
    return [int(float(b[a]) > 0) for a in ALAT]


def kondisi_dibuang(label: list[dict]) -> dict[int, str]:
    per = defaultdict(list)
    for r in sesi.baca_csv(FOLDER, "aktuator.csv"):
        per[r["nama"]].append((float(r["t_host"]), float(r["nilai"])))
    buang = {}
    for b in label:
        for a in ALAT:
            waktu = [t for t, _ in per[a]]
            for off in CEK_AKTUATOR_S:
                i = bisect.bisect_right(waktu, b["t_mulai_host"] + off) - 1
                perintah = float(b.get("lampu_perintah", b[a]) if a == "lampu" else b[a])
                if i < 0 or (per[a][i][1] > 0) != (perintah > 0):
                    buang[int(b["no"])] = f"{a} tidak sesuai perintah menurut aktuator.csv"
                    break
            if int(b["no"]) in buang:
                break
    return buang


def _sidik() -> str:
    h = hashlib.sha256(VERSI_FITUR.encode())
    for nama in ("label.csv", "kamera_index.csv", "aktuator.csv"):
        h.update((FOLDER / nama).read_bytes())
    h.update(json.dumps([UKURAN, POTONG, N_BINGKAI, LANGKAH_BINGKAI, BUANG_AWAL_S, CEK_AKTUATOR_S, sesi.lampu_terbalik(sesi.baca_label(FOLDER))]).encode())
    return h.hexdigest()[:16]


def contoh() -> dict:
    if not FOLDER.exists():
        raise FileNotFoundError(f"data/{SESI}/ belum ada: unduh arsip sesi tim dari kartu Data meja lalu ekstrak "
                                "ke data/ (lihat data/MANIFEST.json).")
    berkas = CACHE / f"{_sidik()}.npz"
    if berkas.exists():
        with np.load(berkas) as z:
            return {k: (z[k].astype(np.float32) if k == "X" else z[k]) for k in z.files}
    label, _ = sesi.koreksi_lampu(sesi.baca_label(FOLDER))
    buang = kondisi_dibuang(label)
    kam = citra.Kamera(FOLDER)
    kolom = {k: [] for k in ("X", "y", "satuan", "ulangan", "kondisi", "cahaya")}
    for b in label:
        if int(b["no"]) in buang:
            continue
        fr = [citra.baca(j, UKURAN, POTONG) for _, j in kam.bingkai(b["t_mulai_host"] + BUANG_AWAL_S, b["t_selesai_host"])]
        for i in range(0, len(fr) - N_BINGKAI + 1, LANGKAH_BINGKAI):
            kolom["X"].append(np.concatenate(fr[i:i + N_BINGKAI]))
            kolom["y"].append(int(KODEK.kode(np.array([keadaan_fisik(b)]))[0]))
            kolom["satuan"].append(int(b["ulangan_blok"]) * 10 + int(b["blok"]))
            kolom["ulangan"].append(int(b["ulangan"]))
            kolom["kondisi"].append(int(b["no"]))
            kolom["cahaya"].append(b["cahaya_ruang"])
    hasil = {k: np.asarray(v, np.float32 if k == "X" else None) for k, v in kolom.items()}
    hasil["dibuang"] = np.array(json.dumps(buang, ensure_ascii=False))
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(berkas, **{k: (v.astype(np.float16) if k == "X" else v) for k, v in hasil.items()})
    hasil["X"] = hasil["X"].astype(np.float16).astype(np.float32)
    return hasil


def bagian() -> dict:
    c = contoh()
    blok = sorted(set(c["satuan"].tolist()))
    _, uji_idx = split.indeks(len(blok), porsi_val=1 / 3)
    uji = [blok[int(i)] for i in uji_idx]
    _, val_idx = split.indeks(6, porsi_val=0.25)
    ulangan_val = sorted(int(i) + 1 for i in val_idx)
    m_uji = pisah.topeng(c["satuan"], uji)
    m_val = ~m_uji & np.isin(c["ulangan"], ulangan_val)
    return {"c": c, "blok": {"uji": uji, "latih": sorted(set(blok) - set(uji))}, "ulangan_val": ulangan_val,
            "latih": ~m_uji & ~m_val, "val": m_val, "uji": m_uji}


class _Standar:
    def __init__(self, X):
        self.mu = X.mean(axis=(0, 2, 3), keepdims=True); self.sd = X.std(axis=(0, 2, 3), keepdims=True) + 1e-6

    def __call__(self, X):
        return ((X - self.mu) / self.sd).astype(np.float32)


def muat(standar: bool = True):
    """X [N, 12, 96, 96] float32 (4 bingkai RGB), y kode 0–7 (kipas·4 + pompa·2 + lampu fisik)."""
    b = bagian(); c = b["c"]
    pisah.periksa_tidak_bocor(c["satuan"][b["latih"] | b["val"]], c["satuan"][b["uji"]])
    X, y = c["X"], c["y"].astype(np.int64)
    if standar:
        X = _Standar(X[b["latih"]])(X)
    return (X[b["latih"]], y[b["latih"]], X[b["val"]], y[b["val"]], X[b["uji"]], y[b["uji"]])
