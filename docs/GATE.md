# Gate backtest TRACAS — satu rujukan

Label: **EDUKASI · BELUM TERBUKTI**. Auto trade **Paper saja**;
Live terkunci sampai gate lolos dan ada perintah eksplisit pemilik.

Berkas ini dan `swarm/aturan.py` di repo tracas-swarm-xauusd adalah
satu-satunya rujukan gate dan aturan swarm. Repo/skill lain menunjuk
ke sini, tidak menyalin angka sendiri-sendiri.

Strategi hanya boleh disebut lolos bila SEMUA terpenuhi pada data
out-of-sample:

- (n OOS >= 231 DAN PF OOS >= 1,2) ATAU (n OOS >= 100 DAN PF OOS >= 1,30)
- t-stat expectancy >= 2
- expectancy > 0 pada biaya 2x
- hasil tetap positif tanpa 10 trade terbaik

Di luar itu vonisnya **BELUM TERBUKTI**.

## Keadaan terakhir (30 Desember 2026)

Backtest 12 agen XAUUSD H1 2022-2026: holdout OOS PF 1,105, t 1,43.
Walk-forward tiga perbaikan semua gagal; terbaik rem konsensus
ekstrem PF 1,119, t 1,59. Positif hanya rezim 2025-2026.
Kesimpulan: belum ada edge terbukti, Live tetap terkunci.

## Aturan swarm kanonis

- 12 agen, keputusan ARAH NAIK/TURUN bila pemenang >= 7/12 dan
  unggul >= 2, selain itu TUNGGU DULU.
- Rem konsensus ekstrem: pemenang >= 9/12 atau margin >= 8 =
  peringatan kelelahan, jangan kejar. Alarm konsensus 80% lama
  dihapus karena konsensus ekstrem terbukti terburuk.
- Panel lima keluarga hanya tampilan anti-dobel suara, bukan sinyal.
- Simulasi 200 agen (`swarm/engine.py`) prototipe skenario, bukan
  mesin live/backtest dan belum di-backtest sebagai mesin itu.
