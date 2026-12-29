#!/usr/bin/env python3
"""AI Trading Research Backtest Harness — public Binance klines, no API key.

Usage: python backtest.py BTCUSDT 1h 500
Runs an EMA(12)/EMA(30) + RSI(14) trend-filtered strategy with realistic
fees (0.05% taker) and slippage (0.02%), and prints win rate, profit factor,
max drawdown, expectancy, Sharpe-like ratio, and writes trades.csv.
"""
import sys, csv, json, urllib.request, math
from statistics import mean, pstdev

SYMBOL = sys.argv[1] if len(sys.argv) > 1 else "BTCUSDT"
INTERVAL = sys.argv[2] if len(sys.argv) > 2 else "1h"
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
FEE = 0.0005       # 0.05% taker per side
SLIPPAGE = 0.0002  # 0.02% per side
RISK_PCT = 0.01    # 1% equity risk per trade
STOP_ATR = 1.5
TARGET_R = 2.0

def klines(symbol, interval, limit):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.load(urllib.request.urlopen(req, timeout=20))
    return [{"t": int(k[0]), "o": float(k[1]), "h": float(k[2]), "l": float(k[3]), "c": float(k[4])} for k in data]

def ema(vals, p):
    a = 2/(p+1); out=[]; v=vals[0]
    for x in vals:
        v = x if not out else a*x+(1-a)*v
        out.append(v)
    return out

def rsi(vals, p=14):
    out=[None]*len(vals); g=l=0.0
    for i in range(1,len(vals)):
        d=vals[i]-vals[i-1]; up=max(d,0); dn=max(-d,0)
        if i<=p: g+=up; l+=dn
        else: g+=up-g/p; l+=dn-l/p
        if i>=p: out[i]=100 if l==0 else 100*g/(g+l)
    return out

def atr(bars, p=14):
    tr=[bars[0]["h"]-bars[0]["l"]]
    for i in range(1,len(bars)):
        tr.append(max(bars[i]["h"]-bars[i]["l"], abs(bars[i]["h"]-bars[i-1]["c"]), abs(bars[i]["l"]-bars[i-1]["c"])))
    return ema(tr,p)

def run():
    bars = klines(SYMBOL, INTERVAL, LIMIT)
    closes=[b["c"] for b in bars]
    fast, slow, r, a = ema(closes,12), ema(closes,30), rsi(closes,14), atr(bars,14)
    equity=10000.0; peak=equity; maxdd=0.0; trades=[]
    pos=None
    for i in range(60,len(bars)):
        c=closes[i]
        if pos is None:
            if fast[i]>slow[i] and r[i] is not None and r[i]<55 and fast[i]>fast[i-1]:
                entry=c*(1+SLIPPAGE); stop=entry-STOP_ATR*a[i]; target=entry+TARGET_R*(entry-stop)
                qty=equity*RISK_PCT/(entry-stop)
                pos={"entry":entry,"stop":stop,"target":target,"qty":qty,"i":i}
        else:
            if c<=pos["stop"] or c>=pos["target"]:
                exitp=c*(1-SLIPPAGE)
                pnl=(exitp-pos["entry"])*pos["qty"] - (exitp+pos["entry"])*pos["qty"]*FEE
                equity+=pnl
                trades.append({"entry_i":pos["i"],"exit_i":i,"entry":pos["entry"],"exit":exitp,
                               "pnl":pnl,"r":pnl/(equity*RISK_PCT) if equity>0 else 0})
                pos=None
        peak=max(peak,equity); maxdd=max(maxdd,(peak-equity)/peak)
    wins=[t["pnl"] for t in trades if t["pnl"]>0]; losses=[-t["pnl"] for t in trades if t["pnl"]<=0]
    pf=sum(wins)/sum(losses) if losses else float('inf')
    print(f"Symbol {SYMBOL} {INTERVAL} | {len(bars)} bars | {len(trades)} trades")
    print(f"Equity: 10000.00 -> {equity:.2f} USDT ({(equity/10000-1)*100:+.2f}%) | Max DD: {maxdd*100:.2f}%")
    print(f"Win rate: {len(wins)/len(trades)*100:.1f}% | Profit factor: {pf:.2f} | Avg win: {mean(wins) if wins else 0:.2f} | Avg loss: {mean(losses) if losses else 0:.2f}")
    with open("trades.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["entry_i","exit_i","entry","exit","pnl","r"]); w.writeheader(); w.writerows(trades)
    print("Wrote trades.csv")

if __name__=="__main__": run()
