"""月1回のデータ総点検（2026-12-05 追加）。分析スクリプトの実行（analysis.yml）で tools/audit_month.py を指定して動かす。
結果はログに出すだけ（ファイルは保存しない）。

見ること
  ・株価：株式分割の反映もれ（直した分）、この1年の分割の記録なしの大きな飛び
  ・PBR・PER・配当利回り・業種比PER：ありえない値（J-Quants の決算で計算）
  ・J-Quants と yfinance（data/fundamentals.json）のランクの食い違い（3段階以上）
  ・年末の反発の候補・保有株の数字
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kabu_75ma_search as k  # noqa: E402
import forward_test2 as ft  # noqa: E402
import splits  # noqa: E402


def main():
    master = k.load_prime_list()
    prices = k.download_prices(master["コード"].tolist(), period="1y")
    names = dict(zip(master["コード"], master["銘柄名"]))
    print("\n===== 株式分割の反映もれ（直した分）")
    for c, d, f in splits.FIXED_PRICES:
        print(f"  {c} {names.get(c, '')} {d} ×{f:.3g}")
    print("\n===== この1年に分割の記録なしで始値が前日の終値の半分以下・2倍以上")
    t = splits.table()
    for c, df in prices.items():
        cl, o = df["Close"].to_numpy(float), df["Open"].to_numpy(float)
        idx = pd.to_datetime(df.index).tz_localize(None).normalize()
        sd = set(t[c][0]) if c in t else set()
        for i in range(1, len(df)):
            r = o[i] / cl[i - 1] if cl[i - 1] > 0 else 1
            if (r < 0.5 or r > 2.0) and idx[i].strftime("%Y-%m-%d") not in sd:
                print(f"  {c} {names.get(c, '')} {idx[i]:%Y-%m-%d} 前日終値 {cl[i - 1]:,.1f} → 始値 {o[i]:,.1f}")

    fins = ft.fins_recent()
    val = ft.valuation(master, prices, fins)
    print("\n===== ありえない値（PBR<0.2・PER<3・配当利回り>7%・業種比PER<0.2）")
    for c, v in sorted(val.items()):
        why = []
        if v["pbr"] is not None and 0 < v["pbr"] < 0.2:
            why.append(f"PBR {v['pbr']:.2f}")
        if v["dy"] is not None and v["dy"] > 7:
            why.append(f"配当 {v['dy']:.1f}%")
        if v["per_rel"] is not None and 0 < v["per_rel"] < 0.2:
            why.append(f"業種比PER {v['per_rel']:.2f}")
        if why:
            print(f"  {c} {names.get(c, '')} 終値 {prices[c]['Close'].iloc[-1]:,.1f}：{'・'.join(why)}")

    fund_j = k.load_fund()
    fund_y = json.load(open("data/fundamentals.json", encoding="utf-8"))
    rj = k.fund_ranks(master, prices, fund_j)
    ry = k.fund_ranks(master, prices, fund_y)
    diff = [(c, rj[c], ry.get(c)) for c in rj if rj[c] is not None and ry.get(c) is not None and abs(rj[c] - ry[c]) >= 3]
    print(f"\n===== ランクが J-Quants と yfinance で3段階以上違う {len(diff)}件（使っているのは J-Quants）")
    for c, a, b in diff[:40]:
        fj, fy = fund_j.get(c, {}), fund_y.get(c, {})
        print(f"  {c} {names.get(c, '')} J {a}／Y {b}  EPS {fj.get('eps')}/{fy.get('eps')} 予想EPS {fj.get('feps')}/{fy.get('feps')} "
              f"BPS {fj.get('bps')}/{fy.get('bps')} 配当 {fj.get('div')}/{fy.get('div')}")

    dd = max(pd.Timestamp(df.index[-1]).strftime("%Y-%m-%d") for df in prices.values())
    print("\n===== 年末の反発の候補")
    for x in ft.ye_candidates(master, prices, dd):
        c = x["code"]
        df = prices[c]
        idx = pd.to_datetime(df.index)
        y0 = df["Close"][idx.year == int(dd[:4])]
        print(f"  {c} {x['name']} 年初 {y0.iloc[0]:,.1f} → {x['close']:,.1f}（{x['ytd']:+.1f}%）・1年の高値 {df['High'].max():,.1f} 安値 {df['Low'].min():,.1f}"
              f"・分割 {[(d, round(f, 3)) for d, f in zip(*t[c])][-2:] if c in t else 'なし'}")
    print("\n===== 保有株")
    for r in ft.manual_positions(prices):
        print(f"  {r['code']} {r['name']} {r.get('shares')}株 買値 {r.get('entry')} 今 {r.get('now')} {r.get('stage')} ロスカット {r.get('stop')}")


if __name__ == "__main__":
    main()
