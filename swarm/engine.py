"""TRACAS Swarm XAUUSD — simulasi multi-agen skenario emas.

Skema terinspirasi konsep umum swarm intelligence (seed -> persona agen ->
simulasi ronde -> laporan), ditulis bersih dari nol. Bukan salinan kode
MiroFish (AGPL-3.0) dan tidak menjalankan kode repo tersebut.

EDUKASI · BELUM TERBUKTI — keluaran simulasi bukan ramalan, bukan sinyal,
bukan saran beli/jual, tanpa janji cuan.
"""
from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, field

SCENARIOS = ("BULL", "BASE", "BEAR")


@dataclass
class Seed:
    """Bahan awal simulasi: keadaan pasar terverifikasi saat ini."""
    price: float
    support: float          # zona demand terdekat di bawah harga
    resistance: float       # zona supply terdekat di atas harga
    yield_10y: float        # yield Treasury AS 10 tahun (%)
    dxy: float              # indeks dolar
    fed_hike_odds: float    # peluang kenaikan bunga Fed berikutnya 0..1
    trend_h4: int           # -1 turun, 0 datar, 1 naik
    fresh_supply_above: bool = False
    fresh_demand_below: bool = False
    news_today: str = ""


@dataclass
class Agent:
    name: str
    role: str
    weights: dict           # bobot kepekaan tiap faktor
    bias: float            # kecenderungan awal -1..1
    memory: list = field(default_factory=list)

    def vote(self, seed: Seed, crowd: float, rng: random.Random) -> float:
        """Skor arah -1 (bearish) .. 1 (bullish) menurut kepribadian agen."""
        w = self.weights
        span = max(seed.resistance - seed.support, 1e-9)
        pos = (seed.price - seed.support) / span          # 0 di support, 1 di resistance
        score = self.bias
        score += w.get("trend", 0) * seed.trend_h4
        score += w.get("yield", 0) * (4.5 - seed.yield_10y) / 1.5
        score += w.get("dxy", 0) * (104.0 - seed.dxy) / 4.0
        score += w.get("fed", 0) * (0.5 - seed.fed_hike_odds)
        score += w.get("zone", 0) * (0.5 - pos)           # dekat support condong pantul
        if seed.fresh_supply_above:
            score -= w.get("fresh", 0)
        if seed.fresh_demand_below:
            score += w.get("fresh", 0)
        score += w.get("crowd", 0) * crowd                # pengaruh kerumunan ronde lalu
        score += rng.gauss(0, 0.08)                       # keragaman individu
        return max(-1.0, min(1.0, score * 0.55))         # kalibrasi anti-ekstrem


ROLES = [
    ("Teknikal Zona", {"zone": 0.9, "fresh": 0.5, "trend": 0.3}),
    ("Pengikut Tren H4", {"trend": 1.0, "crowd": 0.2}),
    ("Fundamental Yield", {"yield": 0.9, "fed": 0.6}),
    ("Pengamat Dolar", {"dxy": 0.9, "yield": 0.3}),
    ("Kontrarian", {"zone": 0.7, "crowd": -0.6}),
    ("Pemburu Likuiditas", {"zone": 0.5, "fresh": 0.7, "crowd": 0.3}),
    ("Manajer Risiko", {"trend": 0.2, "yield": 0.2, "dxy": 0.2}),
    ("Sentimen Kerumunan", {"crowd": 0.9, "trend": 0.3}),
]


def build_agents(n: int, rng: random.Random) -> list[Agent]:
    agents = []
    for i in range(n):
        role, weights = ROLES[i % len(ROLES)]
        jitter = {k: v * rng.uniform(0.7, 1.3) for k, v in weights.items()}
        agents.append(Agent(f"Agen-{i+1:03d}", role, jitter, rng.uniform(-0.15, 0.15)))
    return agents


def simulate(seed: Seed, n_agents: int = 200, rounds: int = 12,
             rng_seed: int = 42) -> dict:
    """Jalankan simulasi ronde: agen berinteraksi lewat sentimen kerumunan."""
    rng = random.Random(rng_seed)
    agents = build_agents(n_agents, rng)
    crowd = 0.0
    history = []
    for r in range(rounds):
        votes = [a.vote(seed, crowd, rng) for a in agents]
        crowd = sum(votes) / len(votes)
        bull = sum(1 for v in votes if v > 0.25) / len(votes)
        bear = sum(1 for v in votes if v < -0.25) / len(votes)
        history.append({"round": r + 1, "crowd": round(crowd, 4),
                        "bull": round(bull, 4), "base": round(1 - bull - bear, 4),
                        "bear": round(bear, 4)})
    final = history[-1]
    probs = {"BULL": final["bull"], "BASE": final["base"], "BEAR": final["bear"]}
    total = sum(probs.values()) or 1.0
    probs = {k: round(v / total * 100, 1) for k, v in probs.items()}
    by_role = {}
    for a in agents:
        by_role.setdefault(a.role, []).append(a.vote(seed, crowd, rng))
    role_view = {r: round(sum(v) / len(v), 3) for r, v in by_role.items()}
    return {
        "label": "EDUKASI · BELUM TERBUKTI",
        "seed": seed.__dict__,
        "agents": n_agents, "rounds": rounds,
        "scenario_percent": probs,
        "invalidation": {
            "BULL": f"batal bila close H1 di bawah support {seed.support}",
            "BEAR": f"batal bila close H1 reclaim di atas resistance {seed.resistance}",
            "BASE": "batal bila close H1 keluar rentang support-resistance",
        },
        "role_view": role_view,
        "history": history,
        "note": "Simulasi skenario, bukan ramalan dan bukan saran transaksi.",
    }


if __name__ == "__main__":
    demo = Seed(price=3540.0, support=3538.0, resistance=3562.0,
                yield_10y=5.08, dxy=106.3, fed_hike_odds=0.83,
                trend_h4=-1, fresh_supply_above=True)
    print(json.dumps(simulate(demo), indent=2, ensure_ascii=False))
