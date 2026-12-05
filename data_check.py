"""毎日のデータ点検（2026-12-03 追加）。ページを作るたびに自動で走り、結果を個人のページの下に出す（通知はしない）。

見ること
  ① データの新しさ：株価・決算・信用残・株式分割の表が古くなっていないか
  ② 株式分割：直近の分割が株価に正しく反映されているか／分割の記録がないのに株価が飛んだ銘柄
  ③ 決算の株数：分割の記録がないのに発行済株式数が大きく変わった開示（合併・記録もれ）
  ④ 異常な数字：PBR・PER・配当利回りがありえない水準／J-Quants と yfinance でBPSが大きく違う
  ⑤ 今日の候補：①〜④に引っかかった銘柄が候補に入っていないか（入っていたら赤で出す）
"""
from __future__ import annotations

import html
import json
import os
from datetime import date, timedelta

import numpy as np
import pandas as pd

CTX: dict = {}          # forward_test2 が fins・val を入れておく


def _bdays_between(a: str, b: str) -> int:
    return int(np.busday_count(np.datetime64(a), np.datetime64(b)))


def run(prices: dict, master: pd.DataFrame, cands: list[dict]) -> dict:
    import splits
    today = date.today().isoformat()
    names = dict(zip(master["コード"], master["銘柄名"]))
    prime = set(master["コード"])
    out = {"ng": [], "warn": [], "ok": [], "flag": {}}

    def flag(code, why, lv="warn"):
        out["flag"].setdefault(code, []).append(why)

    # ① データの新しさ
    pdates = {c: pd.Timestamp(df.index[-1]).strftime("%Y-%m-%d") for c, df in prices.items() if df is not None and len(df)}
    data_date = max(pdates.values()) if pdates else None
    if data_date:
        lag = _bdays_between(data_date, today)
        (out["warn"] if lag > 1 else out["ok"]).append(f"株価：{data_date}まで" + (f"（{lag}営業日前。古い）" if lag > 1 else ""))
        stale = [c for c in prime if c in pdates and _bdays_between(pdates[c], data_date) > 3]
        if stale:
            out["warn"].append(f"株価が3営業日以上止まっている銘柄 {len(stale)}件（売買停止など）：" + "、".join(f"{c} {names.get(c, '')}" for c in stale[:8]))
            for c in stale:
                flag(c, "株価が止まっている")
    fins = CTX.get("fins") or {}
    last_disc = max((r[-1]["DiscDate"] for r in fins.values() if r), default=None)
    if last_disc:
        lag = _bdays_between(last_disc[:10], today)
        (out["warn"] if lag > 3 else out["ok"]).append(f"決算データ：{last_disc[:10]}の開示まで" + ("（古い。J-Quantsの取得を確認）" if lag > 3 else ""))
    else:
        out["ng"].append("決算データが読めない")
    for fn, label, lim in (("data/jq/margin_dates.json", "信用残（週次）", 12), ("data/jq/splits_dates.json", "株式分割の表", 4)):
        try:
            d = max(json.load(open(fn)))
            lag = (date.today() - date.fromisoformat(d)).days
            (out["warn"] if lag > lim else out["ok"]).append(f"{label}：{d}まで" + ("（古い）" if lag > lim else ""))
        except Exception:  # noqa
            out["warn"].append(f"{label}：記録が読めない")

    # 2026-12-05：信用残で、同じ銘柄（4桁）・同じ週に2行以上（優先株の行が混ざるなど）→ 買い残・売り残が混ざる
    try:
        mg = splits.read_margin(usecols=["Date", "Code", "LongVol"])
        mg = mg[mg["Date"] >= (date.today() - timedelta(days=60)).isoformat()]
        mg = mg.assign(c4=mg["Code"].str[:4])
        dup = mg[mg.duplicated(["c4", "Date"], keep=False)]
        if len(dup):
            cs = sorted(set(dup["Code"].str[:4]))
            out["warn"].append(f"信用残で同じ銘柄・同じ週に2行以上 {len(cs)}銘柄（買い残が混ざる）：" + "、".join(f"{c} {names.get(c, '')}" for c in cs[:8]))
    except Exception as e:  # noqa
        out["warn"].append(f"信用残の重複の点検に失敗（{e}）")

    # ② 株式分割
    # 2026-12-05：yfinance の株価が分割を反映していなかった銘柄（取得のときに直した分。直す前の株価だと年初来・75日線などが狂う）
    fx = [x for x in splits.FIXED_PRICES if x[0] in prime]
    if fx:
        out["warn"].append(f"yfinance の株価に株式分割が反映されていなかった {len(fx)}件（分割の表で直して使っています）：" +
                           "、".join(f"{c} {names.get(c, '')} {d} ×{f:.3g}" for c, d, f in fx[:8]))
    t = splits.table()
    since = (date.today() - timedelta(days=14)).isoformat()
    for c, (ds, fs) in t.items():
        for d, f in zip(ds, fs):
            if d < since or c not in prices:
                continue
            df = prices[c]
            idx = pd.to_datetime(df.index).tz_localize(None).normalize()
            i = int(np.searchsorted(idx, pd.Timestamp(d)))
            if 0 < i < len(df) and idx[i] == pd.Timestamp(d):
                r = float(df["Open"].iloc[i]) / float(df["Close"].iloc[i - 1])
                if abs(np.log(r / f)) < np.log(1.25) and (f < 0.8 or f > 1.25):
                    out["ng"].append(f"{c} {names.get(c, '')}：{d}の分割（×{f:.3g}）が株価に反映されていない")
                    flag(c, "分割が株価に未反映", "ng")
                    continue
            out["ok"].append(f"{c} {names.get(c, '')}：{d}に分割（×{f:.3g}）→ 決算・信用残を調整済み")
    for c in prime:
        df = prices.get(c)
        if df is None or len(df) < 6:
            continue
        cl = df["Close"].to_numpy(float)
        o = df["Open"].to_numpy(float)
        idx = pd.to_datetime(df.index).tz_localize(None).normalize()
        for i in range(len(df) - 5, len(df)):
            r = o[i] / cl[i - 1] if cl[i - 1] > 0 else 1
            if r < 0.55 or r > 1.8:
                d = idx[i].strftime("%Y-%m-%d")
                if c in t and d in set(t[c][0]):
                    continue
                out["warn"].append(f"{c} {names.get(c, '')}：{d}に株価が{(r - 1) * 100:+.0f}%飛んだ（分割の記録なし。分割・データの誤りかも）")
                flag(c, "株価の急な飛び")
                break
    # 2026-12-05：1年分さかのぼって、分割の記録がないのに株価が半分以下・2倍以上に飛んだ日（分割の反映もれ・データの誤り）。
    # 年初来の下落（年末の反発）や75日線・新高値の計算が狂うので知らせる（直近5日は上で候補にも印を付ける）
    old = []
    for c in prime:
        df = prices.get(c)
        if df is None or len(df) < 7:
            continue
        cl, o = df["Close"].to_numpy(float), df["Open"].to_numpy(float)
        idx = pd.to_datetime(df.index).tz_localize(None).normalize()
        sd = set()
        for x in (t[c][0] if c in t else []):          # 分割の日の前後2営業日（yfinance の日付のずれ）は除く
            sd |= {str(np.busday_offset(np.datetime64(x[:10]), k, roll="forward")) for k in range(-2, 3)}
        for i in range(1, len(df) - 5):
            r = o[i] / cl[i - 1] if cl[i - 1] > 0 else 1
            d = idx[i].strftime("%Y-%m-%d")
            if (r < 0.5 or r > 2.0) and d not in sd:
                old.append(f"{c} {names.get(c, '')} {d} {(r - 1) * 100:+.0f}%")
                break
    if old:
        out["warn"].append(f"この1年に分割の記録なしで株価が半分以下・2倍以上に飛んだ日がある {len(old)}件（分割・データの誤りかも）：" + "、".join(old[:8]))

    # ③ 決算の株数の急な変化（分割の記録がないもの）
    lim = (date.today() - timedelta(days=45)).isoformat()
    for c, recs in fins.items():
        if c not in prime:
            continue
        sh = [(r["DiscDate"], r.get("ShOutFY")) for r in recs if r.get("ShOutFY") == r.get("ShOutFY") and r.get("ShOutFY")]
        if len(sh) < 2 or sh[-1][0] < lim:
            continue
        k = sh[-1][1] / sh[-2][1]
        if k > 1.3 or k < 0.77:
            out["warn"].append(f"{c} {names.get(c, '')}：{sh[-1][0][:10]}の決算で発行済株式数が{(k - 1) * 100:+.0f}%（分割の記録と合わない。合併・記録もれかも）")
            flag(c, "株数の急な変化")

    # ④ 異常な数字
    val = CTX.get("val") or {}
    odd = []
    for c in prime:
        v = val.get(c)
        if not v:
            continue
        pbr, dy = v.get("pbr"), v.get("dy")
        why = []
        if pbr is not None and 0 < pbr < 0.15:
            why.append(f"PBR {pbr:.2f}倍")
        if dy is not None and dy > 8:
            why.append(f"配当利回り {dy:.1f}%")
        if why:
            odd.append(f"{c} {names.get(c, '')}（{'・'.join(why)}）")
            flag(c, "・".join(why) + "（異常値かも）")
    if odd:
        out["warn"].append(f"ありえない水準の数字 {len(odd)}件：" + "、".join(odd[:10]))
    try:
        y = json.load(open("data/fundamentals.json", encoding="utf-8"))
        import short_rel_pit as sp
        diff, fixed = [], []
        for c in prime:
            recs = fins.get(c)
            if not recs:
                continue
            pf = sp.pit_fund(recs)
            if pf.get("bps_fix"):
                fixed.append((c, pf["bps_fix"]))
            yb = (y.get(c) or {}).get("bps")
            if not yb:
                continue
            jb = pf.get("bps")
            if jb and yb > 0 and jb > 0 and not (1 / 1.5 < jb / yb < 1.5):
                diff.append((c, jb, yb))
        if diff:
            out["warn" if len(diff) > 40 else "ok"].append(
                f"J-Quants と yfinance で1株純資産が1.5倍以上違う {len(diff)}件（J-Quantsの値を使っています）：" +
                "、".join(f"{c} {names.get(c, '')} {jb:,.0f}／{yb:,.0f}円" for c, jb, yb in diff[:6]))
        # 2026-12-05：通期決算のBPSが古い（そのあとの増資・合併・大きな損益で純資産が2割以上変わった）→ 四半期の純資産で直した銘柄
        if fixed:
            fixed.sort(key=lambda x: -abs(np.log(x[1])))
            out["ok"].append(f"1株純資産を四半期の純資産で今の値に直した {len(fixed)}件（通期決算のBPSが古い）：" +
                             "、".join(f"{c} {names.get(c, '')} ×{k:.2f}" for c, k in fixed[:6]))
    except Exception as e:  # noqa
        out["warn"].append(f"yfinance との照合に失敗（{e}）")

    # ⑤ 今日の候補
    for x in cands:
        c = x.get("code")
        if c in out["flag"]:
            out["ng"].append(f"候補の {c} {x.get('name', names.get(c, ''))}：{'・'.join(out['flag'][c])} → 数字を確かめてから")
    print(f"データ点検: 要確認 {len(out['ng'])}件・注意 {len(out['warn'])}件・OK {len(out['ok'])}件")
    for s in out["ng"] + out["warn"]:
        print("  " + s)
    return out


def card(res: dict | None) -> str:
    if not res:
        return ""
    ng, warn, ok = res["ng"], res["warn"], res["ok"]
    if ng:
        head, col = f"データ点検：要確認 {len(ng)}件", "#c8312b"
    elif warn:
        head, col = f"データ点検：注意 {len(warn)}件（候補への影響なし）", "#b26b00"
    else:
        head, col = "データ点検：問題なし", "#1f7a3a"
    li = lambda xs, c: "".join(f'<li style="color:{c}">{html.escape(s)}</li>' for s in xs)
    return (f'<div class="card" style="border-left:5px solid {col}"><details{" open" if ng else ""}><summary style="font-weight:700;color:{col}">{head}</summary>'
            f'<ul style="margin:8px 0 0 18px;padding:0;font-size:13px;line-height:1.6">{li(ng, "#c8312b")}{li(warn, "#8a5a00")}{li(ok, "#555")}</ul>'
            '<p class="sub" style="margin-top:6px">毎日ページを作るときに自動で点検しています（株価・決算・信用残の新しさ、株式分割、株数の急な変化、ありえない数字、今日の候補）。</p></details></div>')
