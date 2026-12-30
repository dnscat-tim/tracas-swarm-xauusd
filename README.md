# TRACAS Swarm XAUUSD

Simulasi multi-agen skenario emas: ratusan agen analis berkepribadian
berbeda membaca seed pasar yang sama, berinteraksi lewat sentimen
kerumunan selama beberapa ronde, lalu menghasilkan persentase skenario
**BULL / BASE / BEAR** lengkap dengan invalidasinya.

> **EDUKASI · BELUM TERBUKTI** — keluaran simulasi bukan ramalan, bukan
> sinyal, bukan saran beli/jual, dan tanpa janji cuan. Swarm hanya boleh
> disebut terbukti sesudah lolos gate backtest di `swarm/gate.py`.

![Contoh](contoh/poster-swarm.png)

## Skema yang diterapkan

Konsep umum swarm intelligence — seed bahan nyata, persona agen,
simulasi ronde, laporan — diterapkan bersih dari nol untuk XAUUSD.
Tidak ada kode MiroFish yang disalin atau dijalankan; repo tersebut
berlisensi AGPL-3.0. Pemetaan skemanya ada di `docs/SKEMA.md`.

1. **Seed** — harga, support, resistance, yield 10 tahun, DXY, peluang
   bunga Fed, tren H4, zona fresh.
2. **Persona agen** — 8 peran: Teknikal Zona, Pengikut Tren H4,
   Fundamental Yield, Pengamat Dolar, Kontrarian, Pemburu Likuiditas,
   Manajer Risiko, Sentimen Kerumunan; tiap agen bobot dan bias sendiri.
3. **Simulasi** — 200 agen × 12 ronde; sentimen kerumunan ronde lalu
   memengaruhi ronde berikutnya (emergensi, bukan voting sekali).
4. **Laporan** — persen skenario, invalidasi close H1, pandangan per
   peran, riwayat ronde.

## Pakai

```bash
python3 swarm/engine.py        # contoh seed 30 Des 2026
python3 -m pytest tests -q     # uji
```

Tanpa dependensi, tanpa kunci API, deterministik dengan `rng_seed`.

## Gate

`swarm/gate.py`: (n OOS ≥ 231 & PF ≥ 1,2) atau (n ≥ 100 & PF ≥ 1,30),
t ≥ 2, expectancy > 0 pada biaya 2×, positif tanpa 10 trade terbaik.
Belum lolos = label **BELUM TERBUKTI** tetap menempel.

Lisensi MIT untuk kode repo ini.
