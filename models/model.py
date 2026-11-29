"""Jalur TL anggota NIM 123450004: MobileNetV3-Small pralatih ImageNet.

Masukan [N, 12, 96, 96] (4 bingkai RGB ditumpuk) dipetakan lewat adaptor 1x1 ke 3 kanal
dan diperbesar ke 128x128 sebelum masuk MobileNetV3-Small. Momentum BatchNorm2d disetel
ke 0.1 agar statistik berjalan menyesuaikan data meja.
"""
from __future__ import annotations

HIPER = {"epoch": 10, "lr": 5e-4, "batch": 32, "wd": 1e-4, "ukuran": 128}


def buat(n_keluaran: int, n_kanal: int = 12):
    """Bangun model Transfer Learning berbasis MobileNetV3-Small."""
    import torch.nn as nn
    from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

    inti = mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.IMAGENET1K_V1)
    inti.classifier[-1] = nn.Linear(inti.classifier[-1].in_features, n_keluaran)
    for m in inti.modules():
        if isinstance(m, nn.BatchNorm2d):
            m.momentum = 0.1

    class TL(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.adaptor = nn.Conv2d(n_kanal, 3, 1) if n_kanal != 3 else nn.Identity()
            self.inti = inti

        def forward(self, x):
            x = nn.functional.interpolate(
                x,
                size=(HIPER["ukuran"], HIPER["ukuran"]),
                mode="bilinear",
                align_corners=False,
            )
            return self.inti(self.adaptor(x))

    return TL()


def jalankan(Xtr, ytr, Xva, yva, Xte, *, seed, latih, cetak="", keluaran=None, kodek=None):
    """Latih model TL pada data latih dan evaluasi pada validasi tiap epoch."""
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
