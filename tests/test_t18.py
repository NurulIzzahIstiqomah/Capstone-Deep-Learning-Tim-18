"""Tes protokol tim 18: kodek biner, lampu fisik, data meja (dilewati bila belum ada)."""
import numpy as np
import pytest

from src.protokol import data
from src.protokol.kodek import KodekBiner


def test_kodek_biner_bolak_balik():
    k = KodekBiner(["kipas", "pompa", "lampu"])
    Y = np.array([[0, 0, 0], [1, 0, 1], [1, 1, 1], [0, 1, 0]])
    assert k.kode(Y).tolist() == [0, 5, 7, 2]
    assert (k.pisah(k.kode(Y)) == Y).all()
    assert k.dekode(np.array([[2.0, -1.0, 0.5]])).tolist() == [5]


def test_lampu_fisik_kebalikan_perintah():
    lab = [{"no": "1", "kipas": "255", "pompa": "0", "lampu": "255", "lux": "61"},
           {"no": "2", "kipas": "0", "pompa": "255", "lampu": "0", "lux": "231"}]
    b, terbalik = data.sesi.koreksi_lampu(lab)
    assert terbalik and data.keadaan_fisik(b[0]) == [1, 0, 0] and data.keadaan_fisik(b[1]) == [0, 1, 1]


nyata = pytest.mark.skipif(not data.FOLDER.exists(), reason=f"data/{data.SESI}/ belum ada")


@nyata
def test_data_meja_blok_uji_terpisah():
    Xtr, ytr, Xva, yva, Xte, yte = data.muat()
    assert Xtr.shape[1:] == (3 * data.N_BINGKAI, data.UKURAN, data.UKURAN)
    b = data.bagian(); c = b["c"]
    assert not set(c["satuan"][b["uji"]].tolist()) & set(c["satuan"][b["latih"] | b["val"]].tolist())
    assert set(np.unique(ytr).tolist()) == set(range(8))


@nyata
def test_label_acak_tidak_lebih_baik_dari_tebakan():
    from sklearn.ensemble import RandomForestClassifier

    b = data.bagian(); c = b["c"]
    F = c["X"].reshape(len(c["X"]), -1, data.UKURAN * data.UKURAN).mean(2)
    kond = c["kondisi"][b["latih"]]
    uk, idx = np.unique(kond, return_index=True)
    peta = dict(zip(uk, np.random.default_rng(0).permutation(c["y"][b["latih"]][idx])))
    Y = data.KODEK.pisah(np.array([peta[k] for k in kond]))
    m = RandomForestClassifier(200, random_state=0, n_jobs=1).fit(F[b["latih"]], Y)
    skor = data.KODEK.skor(c["y"][b["val"]], data.KODEK.gabung(m.predict(F[b["val"]])))
    assert skor < 0.7, f"F1 rata-rata {skor:.2f} dengan label acak terlalu tinggi"
