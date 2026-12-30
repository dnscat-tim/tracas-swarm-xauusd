"""Gate backtest TRACAS: swarm tidak boleh diklaim terbukti sebelum lolos.

Syarat: (n OOS >= 231 dan PF >= 1,2) atau (n >= 100 dan PF >= 1,30),
t >= 2, expectancy > 0 pada biaya 2x, positif tanpa 10 trade terbaik.
"""
import math

from swarm.aturan import GATE


def check_gate(pnls: list[float], cost_per_trade: float = 0.0) -> dict:
    n = len(pnls)
    if n == 0:
        return {"lolos": False, "alasan": "tidak ada trade"}
    gross_win = sum(p for p in pnls if p > 0)
    gross_loss = -sum(p for p in pnls if p < 0)
    pf = gross_win / gross_loss if gross_loss else float("inf")
    mean = sum(pnls) / n
    var = sum((p - mean) ** 2 for p in pnls) / max(n - 1, 1)
    t = mean / (math.sqrt(var) / math.sqrt(n)) if var > 0 else 0.0
    expectancy_2x = mean - 2 * cost_per_trade
    tanpa_10 = sum(sorted(pnls)[:-10]) if n > 10 else sum(pnls)
    syarat_n_pf = ((n >= GATE["n_oos_min_pf_1_2"] and pf >= GATE["pf_min_n_besar"])
                   or (n >= GATE["n_oos_min_pf_1_30"] and pf >= GATE["pf_min_n_kecil"]))
    lolos = bool(syarat_n_pf and t >= GATE["t_min"] and expectancy_2x > 0 and tanpa_10 > 0)
    return {"lolos": lolos, "n": n, "pf": round(pf, 3), "t": round(t, 3),
            "expectancy_biaya_2x": round(expectancy_2x, 4),
            "tanpa_10_terbaik": round(tanpa_10, 2),
            "label": "LOLOS GATE" if lolos else "BELUM TERBUKTI"}
