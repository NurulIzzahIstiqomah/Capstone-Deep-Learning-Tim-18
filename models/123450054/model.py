"""Jalur CNN (NIM 123450054): CNN 2-D ringkas atas urutan 4 bingkai RGB [12, H, W].

Empat blok Conv 3x3 -> BatchNorm -> ReLU -> MaxPool 2 (32 -> 64 -> 128 -> 128),
AdaptiveAvgPool2d(1), Dropout, dan lapisan Linear ke keluaran multi-label.
"""
from __future__ import annotations

HIPER = {"epoch": 25, "lr": 2e-3, "batch": 32, "wd": 1e-4, "dropout": 0.2}


def buat(n_keluaran: int, n_kanal: int = 12):
    """Bangun arsitektur CNN 2-D dengan jumlah kanal masukan dan keluaran dinamis."""
    import torch.nn as nn

    def blok(c_in: int, c_out: int) -> nn.Sequential:
        return nn.Sequential(
            nn.Conv2d(c_in, c_out, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(c_out),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )

    return nn.Sequential(
        blok(n_kanal, 32),
        blok(32, 64),
        blok(64, 128),
        blok(128, 128),
        nn.AdaptiveAvgPool2d(1),
        nn.Flatten(),
        nn.Dropout(HIPER["dropout"]),
        nn.Linear(128, n_keluaran),
    )


def jalankan(Xtr, ytr, Xva, yva, Xte, *, seed, latih, cetak="", keluaran=None, kodek=None):
    """Latih model CNN pada data latih dan evaluasi pada validasi tiap epoch."""
    n_keluaran = keluaran or int(ytr.max()) + 1
    model = buat(n_keluaran, Xtr.shape[1])
    info = latih.latih(
        model,
        Xtr,
        ytr,
        Xva,
        yva,
        seed=seed,
        epoch=HIPER["epoch"],
        lr=HIPER["lr"],
        batch=HIPER["batch"],
        wd=HIPER["wd"],
        cetak=cetak,
        kodek=kodek,
    )
    return model, info
