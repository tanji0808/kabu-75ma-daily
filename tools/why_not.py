"""2026-12-17：指定した銘柄が「75日線ブレイク候補」「空いたお金の75日線の候補」に入らない理由を、条件ごとに出す（調査用）。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
import kabu_75ma_search as k
import forward_test2 as f2

codes = [c.strip() for c in (os.environ.get("CODES") or "6841").split(",") if c.strip()]
master = k.load_prime_list()
sec_of = dict(zip(master["コード"], master["業種"]))
peers = sorted({p for c in codes for p in master.loc[master["業種"] == sec_of.get(c), "コード"]} | set(codes))
prices = k.fix_split_prices(k.download_prices(peers))
val = f2.valuation(master, prices, f2.fins_recent())

def ok(b): return "○" if b else "×"
for code in codes:
    df = prices.get(code)
    print(f"\n==================== {code} {dict(zip(master['コード'], master['銘柄名'])).get(code)}（業種 {sec_of.get(code)}・プライムに{'ある' if code in sec_of else 'ない'}）")
    if df is None or not len(df):
        print("株価が取れない"); continue
    c, h, l, v = df["Close"].astype(float), df["High"], df["Low"], df["Volume"].astype(float)
    L = len(c) - 1
    ma = c.rolling(75).mean()
    print(f"最後の日 {df.index[L]:%Y-%m-%d} 終値 {c.iloc[L]:,.1f}  75日線 {ma.iloc[L]:,.1f}（差 {(c.iloc[L]/ma.iloc[L]-1)*100:+.2f}%）  出来高 {v.iloc[L]:,.0f}")
    print("直近10日 終値/75日線:", " ".join(f"{d:%m/%d}:{a:,.0f}/{b:,.0f}" for d, a, b in zip(df.index[-10:], c.iloc[-10:], ma.iloc[-10:])))
    print("--- 75日線ブレイク候補の条件")
    print(f"  出来高 {v.iloc[L]:,.0f} ≥ {k.MIN_VOLUME:,}  {ok(v.iloc[L] >= k.MIN_VOLUME)}")
    dec = ma.iloc[L - k.DOWN_DAYS] / ma.iloc[L] - 1
    print(f"  75日線が3か月で下がった {dec*100:+.2f}% ≥ {k.MA_DECLINE_MIN*100}%  {ok(dec >= k.MA_DECLINE_MIN)}")
    win = slice(L - k.DOWN_DAYS, L - k.CROSS_WITHIN)
    br = (c.iloc[win] < ma.iloc[win]).mean()
    print(f"  3か月のうち75日線より下の日 {br*100:.1f}% ≥ {k.BELOW_RATIO_MIN*100}%  {ok(br >= k.BELOW_RATIO_MIN)}")
    hi = h.iloc[L - k.DROP_LOOKBACK:L + 1].max(); lo = l.iloc[L - k.DROP_LOOKBACK:L + 1].min()
    print(f"  半年の高値→安値の下げ幅 {(1-lo/hi)*100:.1f}% ≥ {k.DROP_MIN*100}%  {ok(1-lo/hi >= k.DROP_MIN)}")
    r = k.screen(df)
    print(f"  → 判定: {r['状態'] if r else '候補に入らない'}")
    ma_f = c.rolling(25).mean()
    print(f"  （参考）25日線が5日前より上 {ok(ma_f.iloc[L] > ma_f.iloc[L-5])}・今日の出来高倍率 {v.iloc[L]/v.iloc[L-20:L].mean():.2f}（1.5倍以上）")
    print("--- 空いたお金の75日線の候補の条件")
    vv = val.get(code) or {}
    pbr, dy, pr = vv.get("pbr"), vv.get("dy"), vv.get("per_rel")
    print(f"  PBR {pbr} < 1.07  {ok(pbr is not None and pbr < 1.07)}")
    print(f"  配当利回り {dy} ≥ 2.3%  {ok(dy is not None and dy >= 2.3)}")
    print(f"  業種比PER {pr} < 0.95  {ok(pr is not None and pr < 0.95)}")
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1/14, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rsi = 100 - 100 / (1 + up / dn)
    hit = next((t for t in range(L, max(L - 6, 80), -1) if c.iloc[t] > ma.iloc[t] and c.iloc[t-1] <= ma.iloc[t-1]), None)
    print(f"  今日の終値が75日線より上 {ok(c.iloc[L] > ma.iloc[L])}・直近6日で下から抜けた日 {df.index[hit].strftime('%m/%d') if hit else 'なし'}")
    if hit:
        t = hit
        print(f"  抜けた日：5日の上げ {(c.iloc[t]/c.iloc[t-5]-1)*100:+.2f}%（+3%以下）・RSI {rsi.iloc[t]:.1f}（60以下）・出来高20日平均 {v.iloc[t-19:t+1].mean():,.0f}（50万株以上）")
    print(f"  → 判定: {'候補' if any(x['code']==code for x in f2.ma75_candidates({code: df}, val, {})) else '候補に入らない'}")
