# AI_LOG — Tim 18 (Status Alat: Kipas, Pompa, Lampu dari Citra)

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Gemini/Antigravity, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda periksa/ubah dari keluarannya.

| Tanggal | Siapa (NIM / Peran) | Alat | Untuk apa | Apa yang diperiksa/diubah dari keluarannya |
|---|---|---|---|---|

| 2026-11-22 | Penjaga Data | Antigravity | pemeriksaan mutu sesi `sesi-20261117-111347`, `MANIFEST.json`, dan `CATATAN-SESI.md` | menjalankan `python -m src.protokol.mutu`, mengecek langsung bingkai `f000029.jpg` vs `f000043.jpg` serta tabel lux (`231,7` vs `60,8`) untuk memastikan koreksi lampu fisik (`sesi.koreksi_lampu`), dan mengonfirmasi 28 kondisi dibuang akibat Wi-Fi putus serta kesamaan `data_hash` (`a44354239162df3006c8b433520854ef`) |
| 2026-11-22 | Koordinator (`123450109`) | Antigravity | workflow GitHub Actions (`.github/workflows/latih-data-primer.yml`) dan perbaikan struktur repo | menghapus `working-directory: sprint-1` agar sesuai root repo `Capstone-Deep-Learning-Tim-18`, menambahkan modul `src/tim/` yang sempat terlewat setelah melihat log error Actions, serta memverifikasi unduhan data dari Release `data-primer-v1` |
| 2026-11-22 | Koordinator & Jalur (`123450109`, `123450016`, `123450123`) | Antigravity | analisis hasil `seed 1` data primer dan penyesuaian hiperparameter | memeriksa `hasil-primer-seed-1.zip` (CNN & TL `val_acc 0,9780`, sedangkan RNN `0,4945`, Transformer `0,4396`, AE `0,2637`), merapikan folder `123450016`, serta menaikkan epoch & menurunkan `lr` pada Transformer (`40→60`, `lr 1e-4`), RNN (`25→60`, `lr 5e-4`), dan kepala AE |
