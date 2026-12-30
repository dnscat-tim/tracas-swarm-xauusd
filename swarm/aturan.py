"""SUMBER KEBENARAN TUNGGAL swarm TRACAS (live, backtest, repo).

Semua implementasi lain (live v116b, MT5 Remote Paper, crew agents,
skill XAUUSD) wajib mengikuti konstanta dan aturan di berkas ini.
Bila ada perbedaan, berkas ini yang benar dan implementasi lain
yang diperbaiki. Label: EDUKASI - BELUM TERBUKTI, auto trade Paper.
"""

# 12 agen live/backtest (bukan simulasi 200 agen di engine.py).
AGEN = ["Struktur", "Zona Fresh", "Yield", "Dolar", "Sesi", "Momentum",
        "Likuiditas", "FVG", "Candle", "Fundamental", "Volatilitas",
        "Sentimen"]

# Lima keluarga untuk panel anti-dobel suara (tampilan, bukan sinyal:
# varian keluarga 3/5 gagal walk-forward PF 1,032).
KELUARGA = {
    "Tren": ["Struktur", "Volatilitas", "Sentimen"],
    "Zona": ["Zona Fresh", "Likuiditas", "FVG"],
    "Berita": ["Yield", "Dolar", "Fundamental"],
    "Tenaga": ["Momentum", "Candle"],
    "Jam Pasar": ["Sesi"],
}

# Keputusan agen: pemenang minimal 7/12 dan unggul minimal 2 suara.
MIN_SUARA_KEPUTUSAN = 7
MIN_UNGGUL = 2

# Rem konsensus ekstrem (menggantikan alarm konsensus 80% lama):
# temuan 30 Des 2026 konsensus paling ekstrem justru terburuk
# (margin 8 di OOS PF 0,345), jadi ekstrem = peringatan kelelahan,
# bukan pemicu entry. Ambang sama live v113e dan walk-forward.
REM_MIN_PEMENANG = 9      # >= 9/12
REM_MIN_MARGIN = 8        # atau margin >= 8

# Gate backtest satu rujukan (docs/GATE.md).
GATE = {
    "n_oos_min_pf_1_2": 231,
    "pf_min_n_besar": 1.2,
    "n_oos_min_pf_1_30": 100,
    "pf_min_n_kecil": 1.30,
    "t_min": 2.0,
    "expectancy_biaya_2x_positif": True,
    "positif_tanpa_10_terbaik": True,
}

LABEL = "EDUKASI - BELUM TERBUKTI"
AUTO_TRADE = "PAPER"  # Live terkunci sampai gate lolos + perintah pemilik


def keputusan(bull: int, bear: int) -> str:
    """ARAH NAIK / ARAH TURUN / TUNGGU DULU dari hitungan suara."""
    if bull >= MIN_SUARA_KEPUTUSAN and bull - bear >= MIN_UNGGUL:
        return "ARAH NAIK"
    if bear >= MIN_SUARA_KEPUTUSAN and bear - bull >= MIN_UNGGUL:
        return "ARAH TURUN"
    return "TUNGGU DULU"


def rem_ekstrem(bull: int, bear: int, base: int = 0) -> bool:
    # Persis skrip walk-forward: max(bull,bear)>=9 atau |bull-bear|>=8.
    return max(bull, bear) >= REM_MIN_PEMENANG or abs(bull - bear) >= REM_MIN_MARGIN
