# Pemetaan Skema Swarm ke TRACAS

Sumber konsep: MiroFish (666ghj/MiroFish), mesin swarm intelligence
multi-agen. Lisensinya AGPL-3.0, jadi yang diambil hanya **skema
konsepnya**, ditulis ulang bersih; tidak ada kode yang disalin dan
kode repo itu tidak dijalankan (belum diaudit, butuh kunci LLM).

| Tahap skema umum | Penerapan TRACAS Swarm XAUUSD |
|---|---|
| Seed dari dunia nyata | Harga spot, zona support/resistance, yield, DXY, peluang Fed, tren H4, zona fresh |
| Persona agen + memori | 8 peran analis, bobot/bias per agen, sentimen kerumunan sebagai memori bersama |
| Simulasi ronde | 200 agen × 12 ronde, emergensi sentimen |
| Variabel suntikan "God's-eye" | Ubah seed (mis. yield turun, reclaim resistance) lalu simulasi ulang |
| Laporan | Persen BULL/BASE/BEAR + invalidasi + pandangan per peran |
| Interaksi mendalam | Tanya per peran lewat `role_view`; LLM opsional kunci pengguna sendiri, belum dipasang |

Beda penting: TRACAS menambahkan **gate backtest** dan label
**BELUM TERBUKTI**. Simulasi swarm adalah alat menyusun skenario,
bukan bukti edge dan bukan ramalan.
