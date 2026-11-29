"""Jalur RNN anggota NIM 123450016: CNN-LSTM atas urutan T bingkai RGB [3*T, H, W].

Setiap bingkai [3, H, W] dikodekan oleh encoder CNN 2-D yang sama (3 -> 16 -> 32 -> 64),
lalu diproses LSTM 1 lapis (64 unit) atas T langkah waktu dan diproyeksikan ke keluaran multi-label.
"""
from __future__ import annotations

HIPER = {"epoch": 25, "lr": 2e-3, "batch": 32, "wd": 1e-4, "unit": 64, "dropout": 0.2}


def buat(n_keluaran: int, n_kanal: int = 12):
    """Bangun model CNN-LSTM dengan jumlah langkah waktu T = n_kanal // 3."""
    import torch.nn as nn

    T = n_kanal // 3

    def blok(c_in: int, c_out: int) -> nn.Sequential:
        return nn.Sequential(
            nn.Conv2d(c_in, c_out, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(c_out),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )

    class CnnLstm(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.cnn = nn.Sequential(
                blok(3, 16),
                blok(16, 32),
                blok(32, 64),
                nn.AdaptiveAvgPool2d(1),
                nn.Flatten(),
            )
            self.lstm = nn.LSTM(64, HIPER["unit"], batch_first=True)
            self.kepala = nn.Sequential(
                nn.Dropout(HIPER["dropout"]),
                nn.Linear(HIPER["unit"], n_keluaran),
            )

        def forward(self, x):
            B, _, H, W = x.shape
            z = self.cnn(x.reshape(B * T, 3, H, W)).reshape(B, T, -1)
            out, _ = self.lstm(z)
            return self.kepala(out[:, -1])

    return CnnLstm()


def jalankan(Xtr, ytr, Xva, yva, Xte, *, seed, latih, cetak="", keluaran=None, kodek=None):
    """Latih model CNN-LSTM pada data latih dan evaluasi pada validasi tiap epoch."""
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
