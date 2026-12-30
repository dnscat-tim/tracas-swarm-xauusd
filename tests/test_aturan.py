import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from swarm.aturan import AGEN, KELUARGA, GATE, keputusan, rem_ekstrem

def test_12_agen_dan_keluarga_menutup_semua():
    assert len(AGEN) == 12
    anggota = [a for v in KELUARGA.values() for a in v]
    assert sorted(anggota) == sorted(AGEN)

def test_keputusan():
    assert keputusan(7, 5) == "ARAH NAIK"
    assert keputusan(5, 7) == "ARAH TURUN"
    assert keputusan(7, 6) == "TUNGGU DULU"   # unggul < 2
    assert keputusan(6, 0) == "TUNGGU DULU"   # suara < 7

def test_rem_ekstrem_bukan_alarm():
    assert rem_ekstrem(9, 3, 0) is True       # pemenang 9/12
    assert rem_ekstrem(8, 0, 4) is True       # margin 8
    assert rem_ekstrem(7, 5, 0) is False
    assert rem_ekstrem(6, 3, 3) is False

def test_gate_konstanta():
    assert GATE["pf_min_n_besar"] == 1.2 and GATE["t_min"] == 2.0
