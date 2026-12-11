"""自動売買版（三菱UFJ eスマート証券・kabuステーションAPI）の注文ファイルとページ。2026-11-27 作成。

  data/forward_auto.json : 台帳（個人とは別。最初の資金 300万円＝AUTO_CAPITAL）
  data/auto_orders.json  : 翌営業日にパソコン側のプログラム（bridge/kabus_bridge.py）が出す注文の一覧
  auto.html              : 人が見る確認用ページ

ルールは個人の「今日の売買」と同じ（候補・損切り・利確・追いかけ）。違うのは：
  - 100株単位。1回の金額で100株に届かない時は、1回の金額の1.5倍までなら100株買う（2008年からの18年半の検証・目安：300万円→単利+1,875万円（1年平均 約100万円）・最大の落ち込み −68万円・負けた年2回・税引き後の複利で約1.6億円。100株単位の端数は入れていない）。
  - 下げ切りの2516（2026-11-28 追加）：2516の終値が25日線より15%以上下の日の翌朝、余っているお金で資金の20%まで2516を買い、20営業日目の引けで売る（今は手で注文。プログラムには入れていない）。
  - 最初は空売りと75日線の買いはなし（毎日の細かい判定が多いため。慣れたら足す）。年末の反発もなし。
注文の種類（kabuステーションAPIの言葉）：寄成＝寄りで成行、寄指＝寄りで指値、指値、逆指値（損切り）、引成＝引けで成行。
"""
from __future__ import annotations

import html as h
import json
import os

import numpy as np
import pandas as pd

AUTO_CAPITAL = int(os.environ.get("AUTO_CAPITAL", "3000000"))
LEDGER = "data/forward_auto.json"
ORDERS = "data/auto_orders.json"
SIDES = ("gapdown", "kenri", "rebound", "ipo", "newhigh", "ir")
OVER = 1.5
# パソコン側（bridge）を動かしているモード。ページの表示用（2026-12-06）。本番にしたら GitHub の Settings → Variables で AUTO_BRIDGE_MODE=live にする
BRIDGE_MODE = os.environ.get("AUTO_BRIDGE_MODE", "verify")
MODE_TXT = {"dry": "今は練習モード：注文は出さず記録だけ", "verify": "今は検証用環境：本物の注文は出ない", "live": "本番：実際に注文が出ます"}.get(BRIDGE_MODE, f"モード {BRIDGE_MODE}")
NAME = {"newhigh": "新高値", "ipo": "IPO", "ir": "IRトレード", "rebound": "リバウンド", "gapdown": "窓あけ下げ", "kenri": "権利取り前"}


def _unit(side):
    import forward_test2 as ft
    return {"newhigh": ft.UNIT_NH, "ipo": ft.UNIT_IPO, "ir": ft.UNIT_IR, "rebound": ft.UNIT_RB, "gapdown": ft.UNIT_GD, "kenri": ft.UNIT_KR}[side]


def _shares(want, px, side):
    if not px:
        return 0
    if side == "kenri":
        return int(want // px // 10 * 10)                               # ETF（1306）。2026-12-07：売買単位（10口）に合わせて切り下げ（端数があると注文が通らない）
    sh = int(want // px // 100 * 100)
    if not sh and px * 100 <= want * OVER:
        sh = 100
    return sh


def _tv20(df):
    if df is None or len(df) < 21:
        return None
    c, v = df["Close"].to_numpy(float), df["Volume"].to_numpy(float)
    return float(np.mean(c[-20:] * v[-20:]))


def sign(payload: dict) -> str | None:
    """注文ファイルの署名（HMAC-SHA256）。鍵は GitHub の Secrets の AUTO_SIGN_KEY。パソコン側は同じ鍵で確かめる。"""
    import hashlib, hmac
    key = os.environ.get("AUTO_SIGN_KEY", "")
    if not key:
        return None
    body = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=lambda o: o.item() if hasattr(o, "item") else str(o))
    return hmac.new(key.encode(), body.encode(), hashlib.sha256).hexdigest()


def _limits(eq):
    """パソコン側の安全装置の上限。2026-12-06：以前は全手法で「資金の5%×1.5」だったため、IPO・IR・窓あけ（7%）、
    リバウンド（9%）、権利取り前（20%）の注文がこれを超え、ページ・台帳では買ったことになるのに実際は注文が出ない食い違いがあった
    （例：12/7のノースサンド 100株 約30万円 ＞ 上限22.5万円）。手法ごとに「1回の金額×1.5（100株に切り上げる分）×1.1（寄りで上がる分）」にする。"""
    import forward_test2 as ft
    by = {}
    for s in SIDES:
        if s == "kenri":   # 1306は1口単位で切り上げなし。月末月初（10%）と権利取り前（20%）の大きいほう
            by[s] = int(max(eq * _unit(s), min(eq * ft.UNIT_TM, ft.CAP_PER)) * 1.1)
        else:
            by[s] = int(min(eq * _unit(s), ft.CAP_PER) * OVER * 1.1)
    return dict(max_order_yen=int(min(eq * 0.05 * OVER, ft.CAP_PER * OVER)), max_order_yen_by_side=by,
                max_day_buy_yen=int(eq), max_buy_orders=15, min_tv20=3e7)


def _sell_date(r, df):
    """時間で手じまう日（その日の引けで売る）。"""
    import forward_test2 as ft
    idx = pd.to_datetime(df.index).tz_localize(None).normalize()
    dates = [d.strftime("%Y-%m-%d") for d in idx]
    if r["date"] not in dates:
        return None
    i = dates.index(r["date"])
    k = {"newhigh": i + 120, "ipo": i + 120, "ir": i + ft.IR_HOLD, "rebound": i + 1 + ft.RB_HOLD - 1, "gapdown": i + 1}.get(r["side"])
    if r["side"] == "kenri":
        return r.get("sell_date")
    if k is None:
        return None
    if k < len(dates):
        return dates[k]
    return str(np.busday_offset(np.datetime64(dates[-1]), k - (len(dates) - 1), roll="forward"))


def run_auto(prices: dict, cands: dict, info: dict, data_date: str, out_dir: str) -> None:
    import forward_test2 as ft
    led = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {"start": data_date, "capital": AUTO_CAPITAL, "signals": []}
    prev = ft.evaluate(led, prices) if led["signals"] else []
    eq = AUTO_CAPITAL + sum(r.get("pnl", 0) for r in prev if r.get("status") == "決済済み")
    open_ = [r for r in prev if r.get("status") == "保有中" or str(r.get("status", "")).startswith("明日")]
    used = sum(r.get("amount") or 0 for r in open_)
    held = {r["code"] for r in open_}
    _CAP, _cap_add = ft.SIDE_CAP, {}   # 2026-11-28：手法ごとの合計の上限（落ち込み対策）
    n = {k: sum(1 for r in open_ if r["side"] == k) for k in SIDES}
    todays = []
    for side in SIDES:
        for x0 in cands.get(side, []):
            x = {k: v for k, v in x0.items() if k not in ("slot", "why", "shares", "amount", "want", "cap")}
            x["side"] = side
            px = float(x.get("limit") or x.get("close") or 0)
            if side == "kenri" and prices.get("1306") is not None:
                px = float(prices["1306"]["Close"].iloc[-1]); x["close"] = px
            want = min(eq * (ft.UNIT_TM if x0.get("kind") == "monthend" else _unit(side)), ft.CAP_PER if side != "kenri" else 1e12)
            sh = _shares(want, px, side)
            x.update(want=want, shares=sh, amount=round(sh * px))
            if x0.get("mult") == 0:
                x["slot"], x["why"] = "見送り（相場の条件）", x0.get("why_mkt", "")
            elif not sh:
                x["slot"], x["why"] = "100株に届かない", f"100株 {px * 100 / 1e4:,.1f}万円 ＞ 1回の金額の{OVER}倍"
            elif x["code"] in held:
                x["slot"], x["why"] = "すでに保有中", ""
            elif side in _CAP and sum((r.get("amount") or 0) for r in open_ if r["side"] == side) + _cap_add.get(side, 0) + x["amount"] > eq * _CAP[side] * 1.0001:
                x["slot"], x["why"] = "枠がいっぱい", f"{NAME[side]}は合計で資金の{_CAP[side] * 100:.0f}%まで（落ち込みを抑えるため）"
            elif n[side] >= ft.MAX_N[side]:
                x["slot"], x["why"] = "枠がいっぱい", f"{NAME[side]}は同時に{ft.MAX_N[side]}銘柄まで"
            elif used + x["amount"] > eq:
                x["slot"], x["why"] = "枠がいっぱい", f"資金の残り {max(eq - used, 0) / 1e4:,.1f}万円"
            else:
                x["slot"], x["why"] = "枠あり", ""
                n[side] += 1; used += x["amount"]; held.add(x["code"])
                _cap_add[side] = _cap_add.get(side, 0) + x["amount"]
            todays.append(x)
    have = {(s["date"], s["side"], s["code"]) for s in led["signals"]}
    for x in todays:
        if x.get("date", "") >= led["start"] and x["slot"] == "枠あり" and (x["date"], x["side"], x["code"]) not in have:
            led["signals"].append({k: v for k, v in x.items() if k not in ("slot", "why")})
    os.makedirs("data", exist_ok=True)
    json.dump(led, open(LEDGER, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    rows = ft.evaluate(led, prices) if led["signals"] else []
    # ---- 明日の注文の一覧（パソコン側のプログラムが読む）
    orders = []
    for r in rows:
        st = str(r.get("status", ""))
        if r["side"] == "gapdown" and not st == "保有中":
            continue      # 窓あけ下げの買いは gapdown（監視リスト）で出す。2026-12-06：保有中は下の hold に入れる（以前は抜けていて、2日目の損切りと引けの売りが出なかった）
        if st.startswith("明日"):
            if r["side"] == "rebound":
                orders.append(dict(action="buy", kind="指値", code=r["code"], qty=r["shares"], price=r.get("limit"), est=r.get("last_close"), tv20=_tv20(prices.get(r["code"])), side=r["side"], note="前日終値−3%の指値。当日だけ有効"))
            elif r["side"] == "kenri":
                orders.append(dict(action="buy", kind="引成", code="1306", qty=r["shares"], est=r.get("close"), side=r["side"], date=r.get("buy_date"), note="権利取り前：この日の引けで買う"))
            else:
                orders.append(dict(action="buy", kind="寄成", code=r["code"], qty=r["shares"], est=r.get("close"), tv20=_tv20(prices.get(r["code"])), side=r["side"], note="寄りで成行。約定したら損切りの逆指値を入れる"))
        elif st == "保有中":
            df = prices.get(r["code"])
            sd = _sell_date(r, df) if df is not None else None
            o = dict(action="hold", code=r["code"], qty=r["shares"], side=r["side"], entry=r.get("entry"),
                     stop=r.get("stop_px"), tp=r.get("tp_px"), sell_close_on=sd)
            orders.append(o)
    gi = info.get("gd") or {}
    gd = None
    if gi.get("active_tomorrow"):
        unit_ = min(eq * ft.UNIT_GD, ft.CAP_PER)
        gd = dict(active=True, max_n=ft.MAX_N["gapdown"], unit=unit_, gap=ft.GD_GAP, tp=ft.GD_TP, stop=ft.GD_STOP,
                  watch=[dict(code=w["code"], name=w.get("name", ""), prev_close=w["close"], limit=round(w["close"] * (1 - ft.GD_GAP), 1), tv20=w.get("tv20"),
                              qty=_shares(unit_, w["close"] * (1 - ft.GD_GAP), "gapdown")) for w in gi.get("tomorrow") or []])
    # 2026-12-06：祝日・年末年始を飛ばす（以前は土日だけ飛ばしていたので、祝日の翌日はパソコン側が「日付が違う」で何もしなかった）
    _nx = ft.jp_bdays((pd.Timestamp(data_date) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"), (pd.Timestamp(data_date) + pd.Timedelta(days=15)).strftime("%Y-%m-%d"))
    nxt = _nx[0] if _nx else str(np.busday_offset(np.datetime64(data_date), 1, roll="forward"))
    out = dict(made=pd.Timestamp.now(tz="Asia/Tokyo").strftime("%Y-%m-%d %H:%M"), data_date=data_date, for_date=nxt, rule_id=ft.RULE_ID,
               capital=eq, orders=orders, gapdown=gd,
               limits=_limits(eq))
    out["sig"] = sign(out)
    json.dump(out, open(ORDERS, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    banner = login_banner(out)
    page(rows, todays, out, eq, data_date, led["start"], os.path.join(out_dir, "auto.html"), info, banner)
    print(f"自動売買版：明日の買い {sum(1 for o in orders if o['action'] == 'buy')}件・保有 {sum(1 for o in orders if o['action'] == 'hold')}件・"
          f"窓あけ下げ {'対象期間' if gd else 'なし'}・台帳 {len(led['signals'])}件・PCでログイン {'必要' if banner else '不要'}")
    return banner


LOGIN_BUYS = int(os.environ.get("AUTO_LOGIN_BUYS", "3"))   # 2026-12-11：明日の買いがこの件数以上ならPCでのログインをすすめる


def login_banner(out) -> str:
    """2026-12-11：kabuステーションはパスキー必須で自動ログインできない。ふだんはスマホで手動（auto.html の注文メモ）、
    窓あけ下げの対象期間や買いが多い日だけ、朝にPCでログインしてプログラムに任せる。その日だけ目立つお知らせを出す。"""
    nb = sum(1 for o in out["orders"] if o["action"] == "buy")
    gd = out.get("gapdown")
    why = []
    if gd:
        why.append(f"窓あけ下げの対象期間（監視 {len(gd['watch'])}銘柄・8:50〜8:58に気配を見て寄指）")
    if nb >= LOGIN_BUYS:
        why.append(f"買い注文が{nb}件")
    if not why:
        return ""
    return (f'<div style="background:#c0392b;color:#fff;border-radius:10px;padding:12px 14px;margin:10px 0;font-size:15px;line-height:1.6">'
            f'<b>🔑 {h.escape(out["for_date"])} の朝はPCでkabuステーションにログインしてください（8:20まで）</b><br>'
            f'理由：{h.escape("・".join(why))}。手で注文するのは大変なので、プログラムに任せる日です。'
            f'ログインできない時は <a href="auto.html" style="color:#fff">自動売買のページ</a> の「スマホで注文する時のメモ」のとおりに入れてください。</div>')


def manual_memo(out, names) -> str:
    """2026-12-11：スマホで手で注文する時のメモ（プログラムと同じ注文を、その順番で）。"""
    import forward_test2 as ft
    stop_r = {"newhigh": ft.NH_STOP, "ipo": ft.IPO_STOP, "ir": ft.IR_STOP, "rebound": ft.RB_STOP, "gapdown": ft.GD_STOP}
    tp_r = {"ipo": ft.IPO_TP}
    nm = lambda c: f"{c} {names.get(c, '')}".strip()
    li = []
    gd = out.get("gapdown")
    for o in out["orders"]:
        if o["action"] != "buy":
            continue
        sr = stop_r.get(o["side"])
        after = ""
        if sr:
            base = o.get("price") or o.get("est") or 0
            after = f"。約定したら、すぐに損切りの逆指値（売り・当日）＝買値×{1 - sr:.2f}（目安 {base * (1 - sr):,.0f}円）"
            if tp_r.get(o["side"]):
                after += f"、利確の指値＝買値×{1 + tp_r[o['side']]:.2f}（目安 {base * (1 + tp_r[o['side']]):,.0f}円）"
        if o["kind"] == "寄成":
            how = "成行・執行条件「寄付」（8:59までに）"
        elif o["kind"] == "指値":
            how = f"指値 {o['price']:,.0f}円・当日かぎり"
        elif o["kind"] == "引成":
            how = f"成行・執行条件「引け」（{o.get('date') or ''} の15:25まで）"
        else:
            how = o["kind"]
        li.append(f"<li><b>買い</b> {h.escape(nm(o['code']))}　{o['qty']:,}株　{h.escape(how)}{h.escape(after)}</li>")
    if gd:
        li.append(f"<li><b>窓あけ下げ</b>：8:50ごろに下の監視リストの気配を見て、前日終値から−{gd['gap'] * 100:.0f}%以下で始まりそうな銘柄を、"
                  f"下げの大きい順に{gd['max_n']}銘柄まで、表の値段で<b>寄指</b>（指値・執行条件「寄付」）。約定したら損切りの逆指値＝買値×{1 - gd['stop']:.2f}、次の日の引けで売る。"
                  + "".join(f"<br>　{h.escape(w['code'] + ' ' + str(w.get('name', '')))}：{w['limit']:,.0f}円以下なら {w['qty']:,}株" for w in gd["watch"][:40]) + "</li>")
    for o in out["orders"]:
        if o["action"] != "hold":
            continue
        t = f"<li><b>保有</b> {h.escape(nm(o['code']))}　{o['qty']:,}株："
        t += f"損切りの逆指値 {o['stop']:,.0f}円（売り・当日かぎり・毎朝入れ直す）" if o.get("stop") else "損切りの逆指値なし"
        if o.get("tp"):
            t += f"／利確の指値 {o['tp']:,.0f}円（逆指値と同時に入らない時は、逆指値を優先）"
        if o.get("sell_close_on"):
            t += f"／{h.escape(str(o['sell_close_on']))} は引けで成行売り"
        li.append(t + "</li>")
    body = f"<ol style='padding-left:20px;margin:6px 0'>{''.join(li)}</ol>" if li else '<p class="none">明日の注文はありません</p>'
    return (f'<div class="card" style="border:2px solid #2e7d32"><h2>📱 スマホで注文する時のメモ（{h.escape(out["for_date"])}・PCでログインしない日）</h2>{body}'
            f'<p class="sub">プログラムが出すのと同じ注文です。値段は前日の終値からの目安なので、約定した値段で計算し直してください。'
            f'同じ株に逆指値と利確の指値を両方入れられない時は、逆指値（損切り）を優先し、利確の値段に届いたら手で売ります。</p></div>')


def page(rows, todays, out, eq, data_date, start, path, info=None, banner=""):
    import forward_test2 as ft
    info = info or {}
    yen = lambda v: f"{v / 1e4:+,.1f}万円"
    man = lambda v: f"{v / 1e4:,.1f}万円"
    link = lambda x: f'<a href="https://finance.yahoo.co.jp/quote/{x["code"]}.T/chart" target="_blank" rel="noopener">{x["code"]} {h.escape(str(x.get("name", "")))}</a>'

    def table(items, cols):
        if not items:
            return '<p class="none">なし</p>'
        head = "".join(f"<th>{h.escape(c)}</th>" for c, _ in cols)
        body = "".join("<tr>" + "".join(f"<td>{f(x)}</td>" for _, f in cols) + "</tr>" for x in items)
        return f'<div class="tw"><table><tr>{head}</tr>{body}</table></div>'
    buy = [o for o in out["orders"] if o["action"] == "buy"]
    hold = [o for o in out["orders"] if o["action"] == "hold"]
    names = {r["code"]: r.get("name", "") for r in rows}
    for o in buy + hold:
        o.setdefault("name", names.get(o["code"], ""))
    closed = sorted([r for r in rows if r.get("status") == "決済済み"], key=lambda r: r.get("exit_date") or "", reverse=True)
    skip = [x for x in todays if x["slot"] != "枠あり"]
    cl = sum(r.get("pnl", 0) for r in closed); op = sum(r.get("pnl", 0) for r in rows if r.get("status") == "保有中")
    bcols = [("手法", lambda o: NAME.get(o["side"], o["side"])), ("銘柄", link), ("注文", lambda o: h.escape(o["kind"] + (f' {o["price"]:,.0f}円' if o.get("price") else ""))),
             ("株数", lambda o: f'{o["qty"]:,}'), ("メモ", lambda o: h.escape(o.get("note", "")))]
    hcols = [("手法", lambda o: NAME.get(o["side"], o["side"])), ("銘柄", link), ("株数", lambda o: f'{o["qty"]:,}'), ("買値", lambda o: f'{o.get("entry") or 0:,.1f}円'),
             ("損切りの逆指値", lambda o: f'{o["stop"]:,.0f}円' if o.get("stop") else "—"), ("利確の指値", lambda o: f'{o["tp"]:,.0f}円' if o.get("tp") else "なし"),
             ("時間で手じまう日（引成）", lambda o: o.get("sell_close_on") or "—")]
    ccols = [("手法", lambda x: NAME.get(x["side"], x["side"])), ("銘柄", link), ("買った日", lambda x: x.get("entry_date", "")), ("売った日", lambda x: x.get("exit_date", "")),
             ("損益", lambda x: f'{x.get("ret", 0):+.1f}%（{yen(x.get("pnl", 0))}）'), ("理由", lambda x: h.escape(x.get("why", "")))]
    scols = [("手法", lambda x: NAME[x["side"]]), ("銘柄", link), ("理由", lambda x: h.escape(x["slot"] + ("：" + x["why"] if x.get("why") else "")))]
    # ---- 成績表（2026-12-04 追加：12/7（月）の取引から）
    stt = [(NAME.get(k, k), ft.stats(rows, k)) for k in SIDES if any(r["side"] == k for r in rows)]
    alln = sum(v["n"] for _, v in stt); allc = sum(v["closed"] for _, v in stt)
    wins = sum(1 for r in closed if r.get("pnl", 0) > 0)
    mon = {}
    for r in closed:
        mon[str(r.get("exit_date", ""))[:7]] = mon.get(str(r.get("exit_date", ""))[:7], 0) + r.get("pnl", 0)
    days = max(int(np.busday_count(np.datetime64("2026-12-07"), np.datetime64(data_date))) + 1, 0)
    exp = 1_000_000 / 245 * days                        # 18年の検証の1年平均 約100万円 を営業日で割った目安
    srow = "".join(f"<tr><td>{h.escape(nm)}</td><td>{v['n']}</td><td>{v['closed']}</td><td>{'—' if v['win'] is None else str(v['win']) + '%'}</td>"
                   f"<td>{yen(v['pnl_closed'])}</td><td>{yen(v['pnl_open'])}</td></tr>" for nm, v in stt)
    mrow = "".join(f"<tr><td>{k}</td><td>{yen(v)}</td></tr>" for k, v in sorted(mon.items()))
    perf = (f'<div class="card" style="border:2px solid #1f4e79"><h2>成績表（12/7（月）の取引から・{days}営業日）</h2><div class="stats">'
            f'<div class="stat"><div class="k">合計の損益（決済済み＋含み）</div><div class="v">{yen(cl + op)}</div><div class="k">最初の資金の {(cl + op) / AUTO_CAPITAL * 100:+.1f}%</div></div>'
            f'<div class="stat"><div class="k">取引の数（うち決済済み）</div><div class="v">{alln}件（{allc}件）</div></div>'
            f'<div class="stat"><div class="k">勝率（決済済み）</div><div class="v">{"—" if not allc else f"{wins / allc * 100:.0f}%"}</div></div>'
            f'<div class="stat"><div class="k">18年の検証の目安（同じ日数）</div><div class="v">{yen(exp)}</div><div class="k">1年平均 約100万円から。数か月は上下するのが普通</div></div></div>'
            + (f'<div class="tw" style="margin-top:8px"><table><tr><th>手法</th><th>件数</th><th>決済済み</th><th>勝率</th><th>決済済みの損益</th><th>含み損益</th></tr>{srow}</table></div>' if stt else '<p class="none">まだ取引はありません（候補が出て、枠があれば記録されます）。</p>')
            + (f'<div class="tw" style="margin-top:8px"><table><tr><th>月</th><th>決済済みの損益</th></tr>{mrow}</table></div>' if mrow else "")
            + '<p class="sub">ルールどおりに売買した場合の記録（台帳）です。' + h.escape(MODE_TXT) + '。本番を始めたら、実際の約定との差もここに出します。</p></div>')
    gd = out.get("gapdown")
    gd_txt = (f"<p class='warn'>窓あけ下げの対象期間：明日8:50〜8:58に、プログラムが下の監視リスト{len(gd['watch'])}銘柄の気配を見て、"
              f"−5%以下の銘柄を下げの大きい順に{gd['max_n']}銘柄まで寄指で注文します。</p>") if gd else ""
    g_card = ft.g_buy_card(info.get("g2516"), eq, eq - sum((r.get("amount") or 0) for r in rows if r.get("status") == "保有中"), "の引けで売る", "今は手で注文（自動売買のプログラムには入れていない）。")
    html = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>自動売買（eスマート証券）</title><style>
body{{font-family:'Noto Sans JP',system-ui,sans-serif;margin:0;background:#f5f4f0;color:#1d1d1b;font-size:14px;line-height:1.55}}
main{{max-width:1100px;margin:0 auto;padding:16px}}h1{{font-size:18px;margin:4px 0 2px}}h2{{font-size:15px;margin:0 0 8px}}
.card{{background:#fff;border:1px solid #e2e0d8;border-radius:10px;padding:12px 14px;margin:10px 0}}.sub{{font-size:12.5px;color:#6b6a65}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px}}.stat .k{{font-size:11.5px;color:#6b6a65}}.stat .v{{font-size:17px;font-weight:700}}
.tw{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{padding:5px 7px;border-bottom:1px solid #eeece6;text-align:left;vertical-align:top}}
th{{font-size:12px;color:#6b6a65;font-weight:500;white-space:nowrap}}.none{{color:#999}}.warn{{background:#fff4e5;border:1px solid #f0c27b;border-radius:8px;padding:8px 10px}}a{{color:#1f4e79}}
</style></head><body><main>{ft.stale_html(data_date)}
<a href="forward2.html" class="sub">← 個人の今日の売買</a>　<a href="houjin.html" class="sub">🏢 法人</a>
<h1>自動売買（三菱UFJ eスマート証券・kabuステーションAPI）</h1>
<div class="sub">{h.escape(data_date)} 終値時点・{h.escape(out['made'])} 作成。{h.escape(out['for_date'])} の注文。記録開始 {h.escape(start)}。パソコン側のプログラムは data/auto_orders.json を読んで注文します（{h.escape(MODE_TXT)}）。</div>
<div class="card"><div class="stats">
<div class="stat"><div class="k">資金（最初 {AUTO_CAPITAL / 1e4:,.0f}万円＋決済済みの損益）</div><div class="v">{eq / 1e4:,.1f}万円</div></div>
<div class="stat"><div class="k">1回の注文の上限（安全装置・手法ごと）</div><div class="v">{" / ".join(f"{NAME[k]} {man(v)}" for k, v in (out['limits'].get('max_order_yen_by_side') or {}).items()) or man(out['limits']['max_order_yen'])}</div></div>
<div class="stat"><div class="k">決済済みの損益</div><div class="v">{yen(cl)}</div></div>
<div class="stat"><div class="k">保有中の含み損益</div><div class="v">{yen(op)}</div></div></div>
<p class="sub">100株単位（100株に届かなくても1回の金額の1.5倍までなら100株）。手法は新高値・IR・IPO・リバウンド・窓あけ下げ・権利取り前。1回の金額は個人と同じ割合（新高値4%・IR／IPO／窓あけ下げ7%・リバウンド9%、信用は使わない）。空売りは慣れたら足す（75日線の買いは休止中）。<br>2008年からの18年半の検証（300万円・単利・目安）：+1,875万円（1年平均 約100万円・下げ切りの2516を含む）・最大の落ち込み −68万円・負けた年2回（2010・2012年）。税引き後の複利なら約1.6億円。100株単位の端数は入れていないので、実際は少し変わります。<br>※検証の数字は、同じ過去のデータを見ながらルールを何度も調整して選んだ結果です（11/27〜28だけで8回変更）。実際の成績はこれより悪くなりやすいので、上の実際の記録と見比べて判断してください。</p></div>
{banner}
{manual_memo(out, names)}
{perf}
{g_card}
{gd_txt}
<div class="card"><h2>明日出す買い注文（{len(buy)}件）</h2>{table(buy, bcols)}</div>
<div class="card"><h2>保有中と、入れておく売り注文（{len(hold)}件）</h2>{table(hold, hcols)}
<p class="sub">損切りは逆指値（新高値は追いかけのラインも同じ）、利確は指値。値段が変わったら、プログラムが毎朝入れ直す。</p></div>
<div class="card"><h2>見送った候補（{len(skip)}件）</h2>{table(skip, scols)}</div>
<div class="card"><h2>決済済み（{len(closed)}件）</h2>{table(closed[:60], ccols)}</div>
</main></body></html>"""
    open(path, "w", encoding="utf-8").write(html)
