#!/usr/bin/env python3
"""Backtest jujur TRACAS Swarm Verdict (12 agen) di XAUUSD H1 Dukascopy 2022-2026.
Replika logika SwarmVerdictLogic.java + ambang live v110 (>=7/12, unggul >=2).
Aproksimasi yang dinyatakan terbuka:
- Zona Fresh: swing high/low 20 candle terakhir sebagai supply/demand (server zones tidak ada di data historis)
- Candle: engulfing H1 (M15 historis tidak ada)
- Sentimen POC: harga vs rata-rata 50 candle (POC historis tidak ada)
- Yield/Dolar/Fundamental: FRED harian, lag 1 hari (tanpa lookahead); ambang sama seperti aplikasi
  (yield>=5 BEAR, <=4.3 BULL; DXY broad diskala: aplikasi pakai DXY ~106, FRED DTWEXBGS ~115-130,
   dipakai perubahan 20 hari: naik>1% BEAR, turun>1% BULL; fed odds tidak ada historis -> DFF naik 3bln BEAR)
- Sesi: jam WIB dari UTC.
Eksekusi: sinyal close H1, entry open candle berikutnya, SL 1xATR14, TP 2R, maks tahan 24 jam,
satu posisi, verdict terkunci (tidak flip di tengah posisi), biaya 0.50 USD/oz (spread+slippage),
biaya2x 1.00. Parameter tetap a priori, tidak dioptimasi. Holdout OOS = 40% terakhir kronologis.
"""
import json, math, sys
import numpy as np, pandas as pd
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from swarm.aturan import MIN_SUARA_KEPUTUSAN, MIN_UNGGUL, rem_ekstrem
from swarm.gate import check_gate as _cg
def gate_verdict(pnl, pnl2):
    # biaya per trade R tidak tetap; pakai expectancy biaya2x langsung
    r=_cg(list(pnl)); r['expectancy_biaya2x_R']=round(float(sum(pnl2)/len(pnl2)),4) if len(pnl2) else None
    r['vonis']='LOLOS GATE' if (r['lolos'] and r['expectancy_biaya2x_R']>0) else 'BELUM TERBUKTI'
    return r

D = __import__('os').environ.get('TRACAS_DATA_DIR','../tracas-xauusd-skill/data/')
df = pd.read_csv(D+'xauusd_h1.csv', parse_dates=['time_utc'])
df = df.sort_values('time_utc').reset_index(drop=True)
o,h,l,c = [df[x].values.astype(float) for x in ['Open','High','Low','Close']]
t = df['time_utc']
n = len(df)

def ema(x, p):
    k = 2/(p+1); out = np.empty_like(x); out[0]=x[0]
    for i in range(1,len(x)): out[i]=x[i]*k+out[i-1]*(1-k)
    return out
ema8, ema21 = ema(c,8), ema(c,21)
tr = np.maximum(h-l, np.maximum(np.abs(h-np.roll(c,1)), np.abs(l-np.roll(c,1)))); tr[0]=h[0]-l[0]
atr = pd.Series(tr).rolling(14).mean().values
# RSI14 sederhana (gain/loss 14, sama aplikasi)
d = np.diff(c, prepend=c[0])
gain = pd.Series(np.where(d>0,d,0)).rolling(14).sum().values
loss = pd.Series(np.where(d<0,-d,0)).rolling(14).sum().values
rsi = np.where(loss==0,100,100-100/(1+gain/np.maximum(loss,1e-9)))
sma50 = pd.Series(c).rolling(50).mean().values

def fred(f, col):
    s = pd.read_csv(D+f, parse_dates=['observation_date'])
    s = s.set_index('observation_date')[col].astype(float)
    return s
y10 = fred('fred_dgs10.csv','DGS10'); dol = fred('fred_dtwexbgs.csv','DTWEXBGS'); dff = fred('fred_dff.csv','DFF')
days = t.dt.tz_localize(None).dt.normalize() - pd.Timedelta(days=1)  # lag 1 hari
y_v = y10.reindex(days, method='ffill').values
dol_chg = (dol/dol.shift(20)-1).reindex(days, method='ffill').values
dff_chg = (dff-dff.shift(60)).reindex(days, method='ffill').values
hour_wib = (t.dt.hour + 7) % 24

votes = np.zeros((n,12), dtype=int)  # +1 bull -1 bear 0 base
for i in range(60, n):
    v = votes[i]
    hi1,lo1 = h[i-20:i-10].max(), l[i-20:i-10].min()
    hi2,lo2 = h[i-10:i].max(), l[i-10:i].min()
    if hi2>hi1 and lo2>lo1: v[0]=1
    elif hi2<hi1 and lo2<lo1: v[0]=-1
    # zona: supply swing high 20, demand swing low 20; terdekat menentukan
    sup, dem = h[i-20:i].max(), l[i-20:i].min()
    v[1] = -1 if (sup-c[i]) < (c[i]-dem) else 1
    if not np.isnan(y_v[i]): v[2] = -1 if y_v[i]>=5.0 else 1 if y_v[i]<=4.3 else 0
    if not np.isnan(dol_chg[i]): v[3] = -1 if dol_chg[i]>0.01 else 1 if dol_chg[i]<-0.01 else 0
    hr = hour_wib.iloc[i]
    if (15<=hr<23) or hr<2: v[4] = 1 if ema8[i]>ema21[i] else -1
    if 55<=rsi[i]<=75: v[5]=1
    elif 25<=rsi[i]<=45: v[5]=-1
    body=abs(c[i]-o[i]); wu=h[i]-max(o[i],c[i]); wd=min(o[i],c[i])-l[i]
    if wd>body and wd>wu: v[6]=1
    elif wu>body and wu>wd: v[6]=-1
    for j in range(i, max(i-11,2), -1):
        if l[j]>h[j-2]: v[7]=1; break
        if h[j]<l[j-2]: v[7]=-1; break
    p_o,p_c = o[i-1],c[i-1]
    if c[i]>o[i] and p_c<p_o and c[i]>=p_o and o[i]<=p_c: v[8]=1
    elif c[i]<o[i] and p_c>p_o and c[i]<=p_o and o[i]>=p_c: v[8]=-1
    else: v[8]=1 if c[i]>o[i] else -1
    if not np.isnan(dff_chg[i]): v[9] = -1 if dff_chg[i]>0.25 else 1 if dff_chg[i]<-0.25 else 0
    if atr[i]>0 and abs(c[i]-ema21[i])>atr[i]: v[10]=1 if c[i]>ema21[i] else -1
    if not np.isnan(sma50[i]): v[11]=1 if c[i]>sma50[i] else -1

bull=(votes==1).sum(1); bear=(votes==-1).sum(1)
sig=np.zeros(n,dtype=int)
sig[(bull>=MIN_SUARA_KEPUTUSAN)&(bull-bear>=MIN_UNGGUL)]=1
sig[(bear>=MIN_SUARA_KEPUTUSAN)&(bear-bull>=MIN_UNGGUL)]=-1

COST, COST2 = 0.50, 1.00
trades=[]; i=60
while i < n-1:
    if sig[i]==0 or np.isnan(atr[i]) or atr[i]<=0: i+=1; continue
    direction=sig[i]; entry=o[i+1]; risk=atr[i]
    sl=entry-direction*risk; tp=entry+direction*2*risk
    exit_px=None; exit_i=None; reason='timeout24'
    for j in range(i+1, min(i+25,n)):
        if direction==1:
            if l[j]<=sl: exit_px,exit_i,reason=sl,j,'SL'; break
            if h[j]>=tp: exit_px,exit_i,reason=tp,j,'TP'; break
        else:
            if h[j]>=sl: exit_px,exit_i,reason=sl,j,'SL'; break
            if l[j]<=tp: exit_px,exit_i,reason=tp,j,'TP'; break
    if exit_px is None:
        exit_i=min(i+24,n-1); exit_px=c[exit_i]
    pnl_usd=direction*(exit_px-entry)
    trades.append(dict(signal_time=str(t.iloc[i]), entry_time=str(t.iloc[i+1]),
        exit_time=str(t.iloc[exit_i]), dir=int(direction), bull=int(bull[i]), bear=int(bear[i]),
        entry=round(float(entry),2), sl=round(float(sl),2), tp=round(float(tp),2),
        exit=round(float(exit_px),2), reason=reason,
        pnl_r=round(float((pnl_usd-COST)/risk),4),
        pnl_r_biaya2x=round(float((pnl_usd-COST2)/risk),4)))
    i=exit_i+1

tdf=pd.DataFrame(trades)
cut=int(len(tdf)*0.6)
oos=tdf.iloc[cut:]
res={
 'data': f"H1 {t.iloc[0]} s.d. {t.iloc[-1]}, {n} candle",
 'aturan': 'verdict>=7/12 unggul>=2, entry open H1 berikut, SL 1ATR TP 2R maks24j, biaya 0.50 (2x=1.00)',
 'semua': gate_verdict(tdf.pnl_r.values, tdf.pnl_r_biaya2x.values),
 'holdout_oos_40persen_terakhir': gate_verdict(oos.pnl_r.values, oos.pnl_r_biaya2x.values),
 'oos_mulai': oos.signal_time.iloc[0] if len(oos) else None,
 'arah': tdf.dir.value_counts().to_dict(),
 'alasan_keluar': tdf.reason.value_counts().to_dict(),
 'total_R_semua': round(float(tdf.pnl_r.sum()),2),
 'max_drawdown_R': round(float((tdf.pnl_r.cumsum()-tdf.pnl_r.cumsum().cummax()).min()),2),
}
tdf.to_csv('/home/hatch/workspace/tracas-swarm-paper-20261230/trades_swarm.csv',index=False)
oos.to_csv('/home/hatch/workspace/tracas-swarm-paper-20261230/trades_swarm_oos.csv',index=False)
json.dump(res, open('/home/hatch/workspace/tracas-swarm-paper-20261230/hasil_backtest.json','w'), indent=2, ensure_ascii=False)
print(json.dumps(res,indent=2,ensure_ascii=False))
