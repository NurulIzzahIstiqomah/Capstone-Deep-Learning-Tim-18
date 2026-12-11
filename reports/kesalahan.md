# Analisis validasi (seed 1)

Validasi = ulangan [1, 2] di blok latih (91 contoh × 4 bingkai). Label lampu = keadaan fisik.

| Ukuran | penebak mayoritas | TL (MobileNetV3) | RNN (CNN-GRU) | CNN | Transformer | AE | baseline starter | non-DL |
|---|---|---|---|---|---|---|---|---|
| F1 kipas | 0.65 | 0.99 | 0.98 | 0.98 | 0.98 | 0.81 | 0.63 | 0.94 |
| F1 pompa | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.52 | 0.45 | 0.88 |
| F1 lampu | 0.69 | 1.00 | 1.00 | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 |
| **F1 rata-rata 3 alat** | **0.45** | **1.00** | **0.99** | **0.99** | **0.99** | **0.78** | **0.69** | **0.94** |
| ketepatan utuh (3 alat benar) | 0.13 | 0.99 | 0.98 | 0.97 | 0.98 | 0.40 | 0.22 | 0.86 |
| F1 rata-rata · lampu ruang mati | 0.48 | 1.00 | 1.00 | 1.00 | 1.00 | 0.86 | 0.64 | 0.96 |
| F1 rata-rata · lampu ruang menyala | 0.43 | 0.99 | 0.99 | 0.98 | 0.99 | 0.75 | 0.73 | 0.92 |

F1 penebak mayoritas = 0 untuk alat yang mayoritasnya mati (tidak pernah menebak nyala).
