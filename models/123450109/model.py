"""Jalur Transformer anggota NIM 123450109: ConvStem Vision Transformer (ViT) kecil.

Perbaikan Sprint 2: mengganti proyeksi patch linear tunggal dengan stem konvolusional 3 lapis
(12 -> 32 -> 64 -> 64, stride 2 per lapis -> 12x12 = 144 token) agar bias spasial lokal
tertangkap pada dataset ukuran kecil sebelum masuk TransformerEncoder pre-norm 3 lapis.
"""
from __future__ import annotations

HIPER = {
    "epoch": 60,
    "lr": 1e-3,
    "batch": 32,
    "wd": 1e-2,
    "d": 64,
    "lapis": 3,
    "kepala": 4,
    "ffn": 128,
    "dropout": 0.15,
    "maks_token": 144,
}


def buat(n_keluaran: int, n_kanal: int = 12):
    """Bangun arsitektur ConvStem-ViT kecil untuk masukan multi-kanal."""
    import torch
    import torch.nn as nn

    h = HIPER

    class ViTStem(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.stem = nn.Sequential(
                nn.Conv2d(n_kanal, 32, 3, stride=2, padding=1, bias=False),
                nn.BatchNorm2d(32),
                nn.ReLU(),
                nn.Conv2d(32, 64, 3, stride=2, padding=1, bias=False),
                nn.BatchNorm2d(64),
                nn.ReLU(),
                nn.Conv2d(64, h["d"], 3, stride=2, padding=1, bias=False),
                nn.BatchNorm2d(h["d"]),
                nn.ReLU(),
            )
            self.cls = nn.Parameter(torch.zeros(1, 1, h["d"]))
            self.pos = nn.Parameter(torch.zeros(1, h["maks_token"] + 1, h["d"]))
            nn.init.trunc_normal_(self.pos, std=0.02)
            lapis = nn.TransformerEncoderLayer(
                h["d"],
                h["kepala"],
                h["ffn"],
                h["dropout"],
                batch_first=True,
                norm_first=True,
            )
            self.enc = nn.TransformerEncoder(lapis, h["lapis"], enable_nested_tensor=False)
            self.norm = nn.LayerNorm(h["d"])
            self.kepala = nn.Linear(h["d"], n_keluaran)

        def forward(self, x):
            x = self.stem(x).flatten(2).transpose(1, 2)
            x = torch.cat([self.cls.expand(len(x), -1, -1), x], 1) + self.pos[:, : x.shape[1] + 1]
            return self.kepala(self.norm(self.enc(x)[:, 0]))

    return ViTStem()


def jalankan(Xtr, ytr, Xva, yva, Xte, *, seed, latih, cetak="", keluaran=None, kodek=None):
    """Latih model ConvStem-ViT pada data latih dan evaluasi pada validasi tiap epoch."""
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
