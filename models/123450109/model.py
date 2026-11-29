"""Jalur Transformer anggota NIM 123450109: Vision Transformer (ViT) kecil.

Masukan [N, 12, 96, 96] dipotong menjadi patch 8x8 -> 144 token, diproyeksikan ke d=96,
ditambah token [CLS] dan embedding posisi, lalu diproses 4 lapis TransformerEncoder pre-norm.
"""
from __future__ import annotations

HIPER = {
    "epoch": 40,
    "lr": 1e-3,
    "batch": 32,
    "wd": 5e-2,
    "d": 96,
    "lapis": 4,
    "kepala": 4,
    "ffn": 192,
    "dropout": 0.1,
    "tambalan": 8,
    "maks_token": 256,
}


def buat(n_keluaran: int, n_kanal: int = 12):
    """Bangun arsitektur ViT kecil untuk masukan multi-kanal."""
    import torch
    import torch.nn as nn

    h = HIPER

    class ViT(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.proj = nn.Conv2d(n_kanal, h["d"], h["tambalan"], stride=h["tambalan"])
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
            x = self.proj(x).flatten(2).transpose(1, 2)
            x = torch.cat([self.cls.expand(len(x), -1, -1), x], 1) + self.pos[:, : x.shape[1] + 1]
            return self.kepala(self.norm(self.enc(x)[:, 0]))

    return ViT()


def jalankan(Xtr, ytr, Xva, yva, Xte, *, seed, latih, cetak="", keluaran=None, kodek=None):
    """Latih model ViT pada data latih dan evaluasi pada validasi tiap epoch."""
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
