import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from swarm.engine import Seed, simulate
from swarm.gate import check_gate

SEED = Seed(price=3540.0, support=3538.0, resistance=3562.0,
            yield_10y=5.08, dxy=106.3, fed_hike_odds=0.83,
            trend_h4=-1, fresh_supply_above=True)


def test_percent_sums_100():
    r = simulate(SEED, n_agents=120, rounds=8)
    assert abs(sum(r["scenario_percent"].values()) - 100) < 0.5
    assert r["label"].endswith("BELUM TERBUKTI")


def test_deterministic():
    a = simulate(SEED, rng_seed=7)["scenario_percent"]
    b = simulate(SEED, rng_seed=7)["scenario_percent"]
    assert a == b


def test_gate_rejects_small_sample():
    assert check_gate([10.0] * 20)["lolos"] is False


def test_gate_accepts_strong():
    pnls = [30.0] * 160 + [-10.0] * 90
    assert check_gate(pnls, cost_per_trade=1.0)["lolos"] is True
