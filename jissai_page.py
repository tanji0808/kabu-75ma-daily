"""実際の取引のページ（jissai.html）。2026-12-07 追加。
ルールの記録（forward2.json・forward_corp.json など：合図どおりの値段で計算）とは別に、実際に約定した値段だけで損益を出す。
- 持っている株：data/actual_trades.json の open（サイトの合図で買ったもの。ルールの出口を実際の買値で計算）
              ＋ data/manual_positions.json（75日線などの手持ち。forward_test2.manual_positions で判定済みのもの）
- 売った取引：data/actual_trades.json の closed（exit＝売値。未入力のものは「売値の入力待ち」）"""
import html as h
import json
import os

import numpy as np
import pandas as pd

PATH = "data/actual_trades.json"
NAME = {"ipo": "IPO", "ir": "IR", "newhigh": "新高値", "gapdown": "窓あけ下げ", "rebound": "リバウンド", "kenri": "権利取り前", "monthend": "月末月初"}
COST = 0.002


def _rule_eval(p: dict, df: pd.DataFrame) -> dict:
    """サイトの合図で買った株を、今のルールの出口（実際の買値で計算）で判定する。"""
    import forward_test2 as ft
    r = dict(p)
    side = p.get("side")
    buy = float(p["entry"])
    dates = [f"{x:%Y-%m-%d}" for x in df.index]
    o, hi, lo, c = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    e = next((i for i, d in enumerate(dates) if d >= p["entry_date"]), None)
    L = len(c) - 1
    r.update(now=float(c[L]), data_date=dates[L])
    if e is None:
        r.update(order="買った日の株価がまだありません", stop=None)
        return r
    stop, tp, hold, arm, trail = {"ipo": (ft.IPO_STOP, ft.IPO_TP, 120, None, None), "ir": (ft.IR_STOP, None, ft.IR_HOLD, None, None),
                                  "newhigh": (ft.NH_STOP, None, 120, ft.NH_ARM, ft.NH_TRAIL),
                                  "gapdown": (ft.GD_STOP, ft.GD_TP, 2, None, None)}.get(side, (None, None, None, None, None))
    if stop is None:
        r.update(order=f"{NAME.get(side, side)}のルールは「今日の売買」のページで確認してください", stop=None)
        return r
    sl = buy * (1 - stop); tg = buy * (1 + tp) if tp else None; hc = 0.0
    for j in range(e, min(len(c), e + hold)):
        if j > e and o[j] <= sl:
            r.update(status="売り", order=f"{dates[j]}の寄りで逆指値 {sl:,.0f}円 を下回って始まった→売れているはず（売ったら売値を教えてください）"); return r
        if lo[j] <= sl:
            r.update(status="売り", order=f"{dates[j]}に逆指値 {sl:,.0f}円 に届いた→売れているはず（売ったら売値を教えてください）"); return r
        if tg and hi[j] >= tg:
            r.update(status="売り", order=f"{dates[j]}に利確 {tg:,.0f}円 に届いた→売れているはず（売ったら売値を教えてください）"); return r
        hc = max(hc, c[j])
        if arm and hc >= buy * (1 + arm):
            sl = max(sl, buy, hc * (1 - trail))
    end = str(np.busday_offset(np.datetime64(dates[e]), hold - 1, roll="forward"))
    if e + hold - 1 <= L:
        r.update(status="売り", order=f"{end}の引けで期限（{hold}営業日）→売りのはず"); return r
    parts = [f"逆指値 {sl:,.0f}円（買値{(sl / buy - 1) * 100:+.0f}%）"]
    if tg:
        parts.append(f"利確 {tg:,.0f}円（+{tp * 100:.0f}%）とOCO")
    if arm:
        parts.append(f"終値で {buy * (1 + arm):,.0f}円（+{arm * 100:.0f}%）に届いたら、終値の最高値−{trail * 100:.0f}%へ引き上げ")
    parts.append(f"{end}の引けで手じまい（{hold}営業日）")
    r.update(status="保有", stop=sl, order="・".join(parts))
    return r


def run_jissai(prices: dict, manual: list[dict], data_date: str, out_dir: str) -> None:
    import forward_test2 as ft
    A = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"open": [], "closed": []}
    rows = []
    for p in A.get("open", []):
        df = prices.get(p["code"])
        if df is None or len(df) < 2 or df.index[-1] < pd.Timestamp(p["entry_date"]):
            try:
                df = ft.yf_df(p["code"])
            except Exception:  # noqa
                df = None
        if df is None or len(df) < 2:
            rows.append(dict(p, rule=NAME.get(p.get("side"), ""), order="株価が取れませんでした", now=None)); continue
        r = _rule_eval(p, df); r["rule"] = NAME.get(p.get("side"), "")
        rows.append(r)
    for m in manual or []:
        rows.append(dict(m, rule=m.get("rule") or "75日線", account=m.get("account") or "個人"))
    for r in rows:
        if r.get("now"):
            r["pnl"] = (r["now"] - float(r["entry"])) * r["shares"]; r["ret"] = (r["now"] / float(r["entry"]) - 1) * 100
        r["now_txt"] = "—" if r.get("now") is None else f'{r["now"]:,.1f}円（{r.get("data_date", "")}）'
    closed = A.get("closed", [])
    for c_ in closed:
        if not c_.get("exit") and c_.get("exit_at") == "open" and c_.get("exit_date"):   # 「寄りで売った」：その日の始値を売値の目安にする
            df = prices.get(c_["code"])
            if df is None or df.index[-1] < pd.Timestamp(c_["exit_date"]):
                try:
                    df = ft.yf_df(c_["code"])
                except Exception:  # noqa
                    df = None
            if df is not None and pd.Timestamp(c_["exit_date"]) in df.index:
                c_["exit"] = round(float(df.loc[pd.Timestamp(c_["exit_date"]), "Open"]), 1)
                c_["exit_est"] = True
        if c_.get("exit"):
            c_["pnl"] = (float(c_["exit"]) - float(c_["entry"])) * c_["shares"] - (float(c_["exit"]) + float(c_["entry"])) * c_["shares"] * COST / 2
            c_["ret"] = (float(c_["exit"]) / float(c_["entry"]) - 1) * 100

    def link(x):
        return f'<a href="https://finance.yahoo.co.jp/quote/{x["code"]}.T/chart" target="_blank" rel="noopener">{x["code"]} {h.escape(x.get("name", ""))}</a>'

    def man(v):
        return "—" if v is None else f"{v / 1e4:+,.1f}万円"

    def col(v):
        return "#b03030" if (v or 0) < 0 else "#1a7a3a"

    body = ""
    yr = (data_date or "")[:4]
    ylog = []                                               # 2026-12-19：毎日の最新に「今年いくら儲けているか（確定＋含み）」を出す
    for acc in ("個人", "法人"):
        op = [r for r in rows if r.get("account", "個人") == acc]
        cl = [c_ for c_ in closed if c_.get("account", "個人") == acc and c_.get("exit") and (str(c_.get("exit_date") or "")[:4] == yr or not str(c_.get("exit_date") or "")[:4].isdigit())]   # 「12/7より前」のように年のない日付は今年に入れる
        ylog.append((acc, sum(c_.get("pnl") or 0 for c_ in cl), sum(r.get("pnl") or 0 for r in op), len(cl), len(op)))
    ytot = (sum(x[1] for x in ylog), sum(x[2] for x in ylog))
    ycard = ('<div class="card" style="border:2px solid #1a7a3a"><h2 style="margin-top:0">' + yr + '年の損益（確定＋含み）</h2><div class="stats">'
             + "".join(f'<div class="stat"><div class="k">{a}：確定 {man(r_)}（{n1}件）・含み {man(u_)}（{n2}銘柄）</div><div class="v" style="color:{col(r_ + u_)}">{man(r_ + u_)}</div></div>'
                       for a, r_, u_, n1, n2 in ylog)
             + f'<div class="stat" style="border-color:#1a7a3a"><div class="k">合計：確定 {man(ytot[0])}・含み {man(ytot[1])}</div><div class="v" style="color:{col(sum(ytot))}">{man(sum(ytot))}</div></div></div>'
             '<p class="sub">確定は今年売った取引（手数料0.2%を引いた目安）、含みは今持っている株の終値での損益。</p></div>')
    print(f"  今年の損益（{yr}年・{data_date}終値）：" + "／".join(f"{a} 確定 {r_:+,.0f}円（{n1}件）・含み {u_:+,.0f}円（{n2}銘柄）・計 {r_ + u_:+,.0f}円" for a, r_, u_, n1, n2 in ylog)
          + f"／合計 確定 {ytot[0]:+,.0f}円・含み {ytot[1]:+,.0f}円・計 {sum(ytot):+,.0f}円")
    for acc in ("個人", "法人"):
        op = [r for r in rows if r.get("account", "個人") == acc]
        cl = [c_ for c_ in closed if c_.get("account", "個人") == acc]
        if not op and not cl:
            continue
        val = sum((r.get("now") or 0) * r["shares"] for r in op)
        upl = sum(r.get("pnl") or 0 for r in op)
        rpl = sum(c_.get("pnl") or 0 for c_ in cl if c_.get("exit"))
        nwait = sum(1 for c_ in cl if not c_.get("exit"))
        trs = "".join(
            f'<tr style="background:{"#fde8e8" if r.get("status") == "売り" else "#fff"}"><td>{link(r)}<div class="k">{h.escape(r.get("kind", ""))}・{h.escape(r.get("rule", ""))}</div></td>'
            f'<td>{r["shares"]:,}株<div class="k">買値 {float(r["entry"]):,.1f}円（{h.escape(r["entry_date"])}）</div></td>'
            f'<td>{r["now_txt"]}<div class="k" style="color:{col(r.get("pnl"))}">{man(r.get("pnl"))}・{r.get("ret", 0):+.1f}%</div></td>'
            f'<td class="o">{h.escape(r.get("order", ""))}{"<div class=k>" + h.escape(r["due"]) + "が期日</div>" if r.get("due") else ""}</td></tr>'
            for r in op)
        crs = "".join(
            f'<tr><td>{link(c_)}<div class="k">{h.escape(c_.get("kind", ""))}・{h.escape(c_.get("rule", ""))}</div></td>'
            f'<td>{c_["shares"]:,}株<div class="k">買値 {float(c_["entry"]):,.1f}円（{h.escape(c_["entry_date"])}）</div></td>'
            + (f'<td>{float(c_["exit"]):,.1f}円（{h.escape(str(c_.get("exit_date") or ""))}{"・寄りの値段" if c_.get("exit_est") else ""}）</td><td style="color:{col(c_["pnl"])}"><b>{man(c_["pnl"])}</b>・{c_["ret"]:+.1f}%</td>'
               if c_.get("exit") else '<td colspan="2" style="color:#b06000">売値の入力待ち</td>') + '</tr>'
            for c_ in cl)
        body += f'''<div class="card"><h2>{acc}</h2>
<div class="stats"><div class="stat"><div class="k">持っている株の時価（信用の買いを含む）</div><div class="v">{val / 1e4:,.0f}万円</div></div>
<div class="stat"><div class="k">含み損益</div><div class="v" style="color:{col(upl)}">{man(upl)}</div></div>
<div class="stat"><div class="k">売った取引の損益（確定）</div><div class="v" style="color:{col(rpl)}">{man(rpl)}</div>{f'<div class="k">ほかに売値の入力待ち {nwait}件</div>' if nwait else ""}</div></div>
<h3>持っている株（{len(op)}銘柄）</h3><table><tr><th>銘柄</th><th>株数・買値</th><th>今・損益</th><th>ルールの出口（実際の買値で計算）</th></tr>{trs}</table>
<h3>売った取引（{len(cl)}件）</h3><table><tr><th>銘柄</th><th>株数・買値</th><th>売値</th><th>損益（手数料0.2%を引いた目安）</th></tr>{crs or '<tr><td colspan="4">まだありません</td></tr>'}</table></div>'''
    html_ = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>実際の取引</title>
<style>body{{font-family:"Noto Sans JP",system-ui,sans-serif;background:#f6f5f1;color:#1d1c1a;margin:0}}main{{max-width:900px;margin:0 auto;padding:16px}}
h1{{font-size:20px;margin:8px 0 4px}}h2{{font-size:17px;margin:0 0 8px}}h3{{font-size:14px;margin:14px 0 4px}}.sub,.k{{font-size:12px;color:#6b6a65}}a{{color:#1f4e79}}
.card{{background:#fff;border:1px solid #e2e0d8;border-radius:10px;padding:14px 16px;margin:12px 0}}.stats{{display:flex;flex-wrap:wrap;gap:8px}}
.stat{{border:1px solid #e2e0d8;border-radius:8px;padding:6px 10px;min-width:150px}}.stat .v{{font-size:17px;font-weight:700}}
table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{border-bottom:1px solid #eee;padding:6px 4px;text-align:left;vertical-align:top}}th{{font-size:12px;color:#6b6a65}}td.o{{font-size:12px}}</style></head>
<body><main>{ft.stale_html(data_date)}
<a href="forward2.html" class="sub">← 個人の今日の売買</a>　<a href="houjin.html" class="sub">🏢 法人</a>　<a href="docs.html" class="sub">📘 まとめ資料</a>
<h1>📒 実際の取引</h1>
<p class="sub">{h.escape(data_date)} 終値時点。実際に約定した値段だけで計算しています（ルールの成績＝「今日の売買」の記録とは別）。サイトの合図で買った株は、今のルールの出口を<b>実際の買値</b>で計算して表示します。
75日線などの手持ちは「今日の売買」の「自分で買って持っている株」と同じ判定です。買った・売ったら教えてください（data/actual_trades.json に入れます）。</p>
{ycard}{body}</main></body></html>'''
    with open(os.path.join(out_dir, "jissai.html"), "w", encoding="utf-8") as f:
        f.write(html_)
    print(f"  実際の取引のページ：持ち株 {len(rows)}・売った取引 {len(closed)}")
