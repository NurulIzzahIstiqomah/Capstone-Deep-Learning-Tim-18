"""Jalur RNN anggota NIM 123450016: CNN-GRU dengan pooling spasial 2x2 atas urutan T bingkai RGB.

Perbaikan Sprint 2: mengganti AdaptiveAvgPool2d(1) dengan AdaptiveAvgPool2d(2) agar letak alat
tidak tercampur sebelum diproses GRU 1 lapis (64 unit) pada T=4 langkah waktu.
"""
from __future__ import annotations

HIPER = {"epoch": 50, "lr": 1e-3, "batch": 32, "wd": 1e-4, "unit": 64, "dropout": 0.2, "sel": "GRU"}


def buat(n_keluaran: int, n_kanal: int = 12):
    """Bangun model CNN-GRU dengan jumlah langkah waktu T = n_kanal // 3."""
    import torch.nn as nn

    T = max(1, n_kanal // 3)

    def blok(c_in: int, c_out: int) -> nn.Sequential:
        return nn.Sequential(
            nn.Conv2d(c_in, c_out, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(c_out),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )

    class CnnGru(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.cnn = nn.Sequential(
                blok(3, 16),
                blok(16, 32),
                blok(32, 64),
                nn.AdaptiveAvgPool2d(2),
                nn.Flatten(),
            )
            self.rnn = nn.GRU(64 * 4, HIPER["unit"], batch_first=True)
            self.kepala = nn.Sequential(
                nn.Dropout(HIPER["dropout"]),
                nn.Linear(HIPER["unit"], n_keluaran),
            )

        def forward(self, x):
            B, _, H, W = x.shape
            z = self.cnn(x.reshape(B * T, 3, H, W)).reshape(B, T, -1)
            out, _ = self.rnn(z)
            return self.kepala(out[:, -1])

    return CnnGru()


def jalankan(Xtr, ytr, Xva, yva, Xte, *, seed, latih, cetak="", keluaran=None, kodek=None):
    """Latih model CNN-GRU pada data latih dan evaluasi pada validasi tiap epoch."""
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
