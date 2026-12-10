"""Pembanding non-deep learning Tim 18: Histogram warna + HOG + gerak -> Random Forest.

    python models/non-dl/run.py --seed 1 [--final]

Ekstraksi fitur per contoh (4 bingkai RGB sebelum normalisasi):
1. Histogram warna RGB (8 bin per kanal pada bingkai terakhir): 24 fitur
2. Kisi kecerahan rata-rata 4x4 (rata-rata 4 bingkai): 16 fitur
3. HOG sederhana (8 bin orientasi, sel 2x2 pada citra abu-abu rata-rata): 32 fitur
4. Gerak antarbingkai per kisi 4x4 (selisih absolut antarbingkai berurutan): 16 fitur
Total: 88 fitur -> RandomForestClassifier multi-keluaran (3 alat: kipas, pompa, lampu).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR))
from src.protokol import data  # noqa: E402
from src.tim import latih  # noqa: E402

FOLDER = Path(__file__).resolve().parent.name


def _rata_kisi(abu: np.ndarray, grid: int = 4) -> np.ndarray:
    """Hitung rata-rata intensitas per kisi grid x grid untuk tensor [N, H, W]."""
    N, H, W = abu.shape
    return abu.reshape(N, grid, H // grid, grid, W // grid).mean(axis=(2, 4)).reshape(N, -1)


def _hist_warna(bingkai: np.ndarray, bins: int = 8) -> np.ndarray:
    """Histogram ternormalisasi per kanal RGB pada bingkai [N, 3, H, W]."""
    luas = float(bingkai.shape[2] * bingkai.shape[3])
    bagian = []
    for c in range(3):
        h = np.stack([np.histogram(img[c], bins=bins, range=(0.0, 1.0))[0] for img in bingkai])
        bagian.append(h / luas)
    return np.concatenate(bagian, axis=1)


def _hog_sederhana(abu: np.ndarray, sel: int = 2, n_bin: int = 8) -> np.ndarray:
    """Histogram of Oriented Gradients (HOG) berbobot magnitudo per sel sel x sel."""
    gy, gx = np.gradient(abu, axis=(1, 2))
    mag = np.hypot(gx, gy)
    sudut = np.mod(np.arctan2(gy, gx), np.pi)
    bin_idx = np.minimum((sudut / np.pi * n_bin).astype(int), n_bin - 1)
    N, H, W = abu.shape
    hasil = np.zeros((N, sel, sel, n_bin), dtype=np.float32)
    for r in range(sel):
        for c in range(sel):
            sl = (
                slice(None),
                slice(r * H // sel, (r + 1) * H // sel),
                slice(c * W // sel, (c + 1) * W // sel),
            )
            for k in range(n_bin):
                hasil[:, r, c, k] = (mag[sl] * (bin_idx[sl] == k)).sum(axis=(1, 2))
    hasil /= hasil.sum(axis=3, keepdims=True) + 1e-6
    return hasil.reshape(N, -1)


def ekstrak_fitur(X: np.ndarray) -> np.ndarray:
    """Ubah tensor urutan bingkai [N, 3*T, H, W] menjadi vektor 88 fitur tabular."""
    seq = X.reshape(len(X), data.N_BINGKAI, 3, X.shape[-2], X.shape[-1])
    hist = _hist_warna(seq[:, -1], bins=8)
    abu_seq = seq.mean(axis=2)
    abu_rata = abu_seq.mean(axis=1)
    kisi = _rata_kisi(abu_rata, grid=4)
    hog = _hog_sederhana(abu_rata, sel=2, n_bin=8)
    gerak = _rata_kisi(np.abs(np.diff(abu_seq, axis=1)).mean(axis=1), grid=4)
    return np.concatenate([hist, kisi, hog, gerak], axis=1).astype(np.float32)


def main() -> None:
    from sklearn.ensemble import RandomForestClassifier

    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--perangkat", default="cpu laptop")
    a = ap.parse_args()

    t0 = time.time()
    Xtr, ytr, Xva, yva, Xte, _ = data.muat(standar=False)
    clf = RandomForestClassifier(
        n_estimators=300,
        min_samples_leaf=2,
        random_state=a.seed,
        n_jobs=1,
    )
    clf.fit(ekstrak_fitur(Xtr), data.KODEK.pisah(ytr))
    pred_val = data.KODEK.gabung(clf.predict(ekstrak_fitur(Xva)))
    pred_test = data.KODEK.gabung(clf.predict(ekstrak_fitur(Xte))) if a.final else None

    metrik = data.metrik_tim(yva, pred_val)
    tambahan = {
        "jalur": "non-dl",
        "seed": a.seed,
        "fitur": "histogram warna (24) + kisi kecerahan (16) + HOG (32) + gerak (16) = 88",
        **metrik,
    }
    latih.tulis_hasil(FOLDER, "non-dl-rf", a.seed, pred_val, pred_test, time.time() - t0, a.perangkat, tambahan)


if __name__ == "__main__":
    main()
