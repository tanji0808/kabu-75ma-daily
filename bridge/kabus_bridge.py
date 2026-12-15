"""kabuステーションAPI（三菱UFJ eスマート証券）に、毎日の注文を出すプログラム。Windows のパソコン（またはWindowsサーバー）で動かす。

前提
  - kabuステーションを起動してログインしておく（APIの設定でパスワードを決めておく）
  - Python 3.10 以上。追加のライブラリは不要（標準ライブラリだけ）
  - 環境変数 KABUS_API_PASSWORD に APIパスワード

モード（--mode）
  dry    : 練習モード（初期値）。注文を出さず、出すはずの注文を画面とログに出すだけ。APIにもつながない。
  verify : 検証環境（ポート18081）。kabuステーションの「検証用」につないで、本物のお金を使わずに注文を試す。
  live   : 本番（ポート18080）。実際に注文が出る。最初の数週間は使わない。

仕事（--job）。Windowsの「タスク スケジューラ」で平日に次の時刻に動かす：
  morning  8:30  前の晩に作った注文（data/auto_orders.json）を読み、寄りの買い・リバウンドの指値・保有株の損切り（逆指値）を出す
  gapdown  8:52  窓あけ下げの対象期間なら、監視リストの気配を見て、−5%以下の銘柄に寄指を出す（下げの大きい順に最大10銘柄）
  after    9:10  寄りで約定した買いに、損切りの逆指値を付ける
  watch    9:15〜15:20 の間ずっと  利確の値段に届いたら、損切りの注文を取り消して売る（APIにOCOがないため）
  close    14:45 時間で手じまう日の銘柄を、損切りの注文を取り消して引成で売る

安全装置
  - 注文ファイルの署名を確かめる（環境変数 KABUS_SIGN_KEY ＝ GitHub の Secrets の AUTO_SIGN_KEY と同じ鍵）。
    署名が合わないファイルは使わない。verify / live では鍵の設定が必須。
  - おかしな注文ははじく：銘柄コードの形・売買代金（20日平均）3,000万円未満・前日の値段から大きく離れた指値・1日の買いの件数の上限
  - 売りは、実際に持っている株数までしか出さない（verify / live）
  - 1回の注文の上限金額（auto_orders.json の limits.max_order_yen）を超える注文は出さない
  - 1日の買いの合計が資金を超える注文は出さない
  - 注文ファイルの日付（for_date）が今日でなければ新しい買いはしない（1週間以内の古いファイルなら、損切り・利確・手じまいだけ出す）
  - 環境変数 KABUS_STOP=1・このフォルダの STOP ファイル・GitHub の data/auto_halt.txt が stop のどれかなら、新しい買いを出さない
    （GitHubに届かず確かめられない時も買わない）。損切り・利確・時間の手じまいは止めない

注意：kabuステーションAPIの項目名・コード（FrontOrderType など）は公式の資料で確認してから live にすること。
      まず dry → verify の順に動かし、ログ（bridge_log.txt）を見て確かめる。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.request

ORDERS_URL = os.environ.get("KABUS_ORDERS_URL", "https://raw.githubusercontent.com/tanji0808/kabu-75ma-daily/main/data/auto_orders.json")
HERE = os.path.dirname(os.path.abspath(__file__))
# 2026-12-04：スマホからの緊急停止。GitHub の data/auto_halt.txt の1行目が「stop」なら、新しい注文を出さない
# （損切りの逆指値など、すでに出ている注文は消さない＝守りの注文は残す）。GitHubのアプリ・サイトから書き換えるか、Claudeに頼む
HALT_URL = os.environ.get("KABUS_HALT_URL", "https://api.github.com/repos/tanji0808/kabu-75ma-daily/contents/data/auto_halt.txt")
LOG = os.path.join(HERE, "bridge_log.txt")
STATE = os.path.join(HERE, "bridge_state.json")   # 今日出した注文の控え（同じ注文を二重に出さないため）

# kabuステーションAPI の注文の種類（公式資料で要確認）
FOT = {"寄成": 13, "引成": 16, "指値": 20, "寄指": 21, "成行": 10, "逆指値": 30}
SIDE_BUY, SIDE_SELL = "2", "1"


def log(msg: str) -> None:
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


class Kabus:
    def __init__(self, mode: str):
        self.mode = mode
        self.base = f"http://localhost:{18081 if mode == 'verify' else 18080}/kabusapi"
        self.token = None

    def _req(self, method, path, body=None, auth=True):
        if self.mode == "dry":
            raise RuntimeError("dry モードではAPIにつながない")
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method, headers={"Content-Type": "application/json"})
        if auth:
            req.add_header("X-API-KEY", self.token or "")
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode() or "null")

    def login(self):
        if self.mode == "dry":
            return
        pw = os.environ.get("KABUS_API_PASSWORD", "")
        if not pw:
            raise SystemExit("環境変数 KABUS_API_PASSWORD がありません")
        self.token = self._req("POST", "/token", {"APIPassword": pw}, auth=False)["Token"]

    def board(self, code):
        return self._req("GET", f"/board/{code}@1")

    def positions(self):
        return self._req("GET", "/positions?product=1")      # 現物

    def orders(self):
        return self._req("GET", "/orders?product=0")

    def cancel(self, order_id):
        if self.mode == "dry":
            log(f"  [練習] 取消 {order_id}"); return
        return self._req("PUT", "/cancelorder", {"OrderId": order_id, "Password": os.environ.get("KABUS_TRADE_PASSWORD", "")})

    def send(self, side, code, qty, kind, price=0, trigger=None, note=""):
        body = {"Password": os.environ.get("KABUS_TRADE_PASSWORD", ""), "Symbol": str(code), "Exchange": 9,   # 9＝SOR（手数料無料の条件）
                "SecurityType": 1, "Side": side, "CashMargin": 1, "DelivType": 2 if side == SIDE_BUY else 0,
                "FundType": "AA" if side == SIDE_BUY else "  ", "AccountType": 4, "Qty": int(qty),
                "FrontOrderType": FOT[kind], "Price": float(price or 0), "ExpireDay": 0}
        if kind == "逆指値":
            body["Price"] = 0
            body["ReverseLimitOrder"] = {"TriggerSec": 1, "TriggerPrice": float(trigger), "UnderOver": 1, "AfterHitOrderType": 1, "AfterHitPrice": 0}
        what = f"{'買い' if side == SIDE_BUY else '売り'} {code} {qty}株 {kind}" + (f" {price:,.0f}円" if price else "") + (f" 逆指値 {trigger:,.0f}円以下" if trigger else "")
        if self.mode == "dry":
            log(f"  [練習] {what}  {note}")
            return {"OrderId": f"dry-{code}-{kind}"}
        r = self._req("POST", "/sendorder", body)
        log(f"  [{self.mode}] {what} → {r}  {note}")
        return r


def halted() -> str | None:
    """緊急停止の確認。止まっているなら理由を返す。GitHubに届かないときは止めない（ログに書く）。"""
    if os.environ.get("KABUS_STOP") == "1" or os.path.exists(os.path.join(HERE, "STOP")):
        return "このパソコンの STOP ファイル（または KABUS_STOP）"
    try:
        import base64
        req = urllib.request.Request(HALT_URL, headers={"Accept": "application/vnd.github+json", "Cache-Control": "no-cache"})
        with urllib.request.urlopen(req, timeout=15) as r:
            txt = base64.b64decode(json.loads(r.read().decode())["content"]).decode("utf-8", "ignore")
        first = (txt.strip().splitlines() or [""])[0].strip().lower()
        if first.startswith("stop"):
            return "GitHub の data/auto_halt.txt が stop（スマホからの緊急停止）"
    except Exception as e:  # noqa
        # 2026-12-06：確かめられない時は「止める」側に倒す（止まるのは新しい買いだけ。損切り・利確・手じまいは出す）
        log(f"  （緊急停止の確認ができなかった：{e}）")
        return f"緊急停止の確認ができなかった（{e}）ので、念のため新しい買いはしない"
    return None


def load_orders():
    if os.path.exists(ORDERS_URL):                                    # 手元のファイルを指定した場合（試し用）
        return json.load(open(ORDERS_URL, encoding="utf-8"))
    with urllib.request.urlopen(ORDERS_URL, timeout=20) as r:
        return json.loads(r.read().decode())


def verify_sig(od: dict, mode: str) -> bool:
    import hashlib, hmac
    key = os.environ.get("KABUS_SIGN_KEY", "")
    if not key:
        if mode == "dry":
            log("  （署名の鍵がないので確かめていない：練習モードなので続ける）"); return True
        log("署名の鍵（KABUS_SIGN_KEY）がない。verify / live では動かない"); return False
    sig = od.get("sig")
    body = {k: v for k, v in od.items() if k != "sig"}
    calc = hmac.new(key.encode(), json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(), hashlib.sha256).hexdigest()
    if not sig or not hmac.compare_digest(sig, calc):
        log("注文ファイルの署名が合わない。書き換えられた可能性があるので何もしない"); return False
    return True


def sane(o: dict, limits: dict) -> str | None:
    """おかしな注文なら理由を返す。"""
    import re
    code = str(o.get("code", ""))
    if not re.fullmatch(r"[0-9][0-9A-Z]{3}", code):
        return f"銘柄コードの形がおかしい（{code}）"
    if o.get("side") == "kenri":
        return None if code == "1306" else "権利取り前はTOPIX連動ETF（1306）だけ"
    tv = o.get("tv20")
    if tv is None or tv < limits.get("min_tv20", 3e7):
        return f"売買代金が小さい（20日平均 {0 if tv is None else tv / 1e4:,.0f}万円）"
    ref = o.get("est") or o.get("prev_close")
    px = o.get("price") or o.get("limit")
    if px and ref and not (0.6 * ref <= px <= 1.1 * ref):
        return f"指値 {px:,.0f}円 が前日の値段 {ref:,.0f}円 から離れすぎ"
    if int(o.get("qty", 0)) <= 0 or int(o.get("qty", 0)) % 100 != 0:
        return f"株数がおかしい（{o.get('qty')}）"
    return None


def held_qty(api) -> dict:
    if api.mode == "dry":
        return {}
    out = {}
    for p in api.positions() or []:
        out[p.get("Symbol")] = out.get(p.get("Symbol"), 0) + int(p.get("LeavesQty") or 0)
    return out


def state():
    try:
        s = json.load(open(STATE, encoding="utf-8"))
    except Exception:
        s = {}
    today = dt.date.today().isoformat()
    return s if s.get("date") == today else {"date": today, "sent": {}}


def save(s):
    json.dump(s, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def max_order(limits, side) -> float:
    """1回の注文の上限。手法ごとの上限（max_order_yen_by_side）があればそちらを使う（2026-12-06）。"""
    return (limits.get("max_order_yen_by_side") or {}).get(side) or limits["max_order_yen"]


def place(api, st, key, *args, **kw):
    """注文を1つ出して、すぐに控えを保存する（2026-12-06）。
    1つ失敗しても次の注文（特に損切り）は続け、やり直した時に同じ注文を二重に出さない。"""
    try:
        r = api.send(*args, **kw)
    except Exception as e:  # noqa
        log(f"  ！注文に失敗：{args[:4]} {e}")
        return None
    st["sent"][key] = r.get("OrderId") if isinstance(r, dict) else None
    save(st)
    return r


def guard(o, limits, spent, price):
    amt = (price or 0) * o["qty"]
    cap = max_order(limits, o.get("side"))
    if amt > cap:
        log(f"  見送り（1回の上限 {cap:,.0f}円 を超える）：{o['code']} {amt:,.0f}円"); return False
    if spent + amt > limits["max_day_buy_yen"]:
        log(f"  見送り（1日の上限を超える）：{o['code']}"); return False
    return True


def job_morning(api, od, st, halt=None):
    limits = od["limits"]; spent = st.get("spent", 0)
    held = held_qty(api)
    nbuy = sum(1 for k in st["sent"] if k.startswith("buy-") or k.startswith("gd-"))
    for o in od["orders"]:
        key = f"{o['action']}-{o['code']}-{o.get('kind', 'stop')}"
        if key in st["sent"]:
            continue
        if o["action"] == "buy":
            if halt:
                log(f"  見送り（停止中）：買い {o['code']}"); continue
            if o["kind"] == "引成" and o.get("date") and o["date"] != dt.date.today().isoformat():
                continue
            bad = sane(o, limits)
            if bad:
                log(f"  見送り（{bad}）：{o['code']}"); continue
            if nbuy >= limits.get("max_buy_orders", 15):
                log(f"  見送り（1日の買いの件数の上限 {limits.get('max_buy_orders', 15)}件）：{o['code']}"); continue
            nbuy += 1
            px = o.get("price") or 0
            est = px or o.get("est") or 0                               # 寄成は前日終値で金額を見積もる
            if not est or not guard(o, limits, spent, est * 1.1):       # 寄りで1割上がっても上限内か
                if not est:
                    log(f"  見送り（値段の目安がない）：{o['code']}")
                continue
            r = place(api, st, key, SIDE_BUY, o["code"], o["qty"], o["kind"], price=px, note=o.get("note", ""))
            if r is not None:
                spent += est * o["qty"]; st["spent"] = spent
        elif o["action"] == "hold" and o.get("stop"):
            if o.get("sell_close_on") == dt.date.today().isoformat():
                continue                                       # 今日が手じまいの日：close の仕事で引成
            q = o["qty"] if api.mode == "dry" else min(o["qty"], held.get(o["code"], 0))
            if q <= 0:
                log(f"  損切りを出さない（持っていない）：{o['code']}"); continue
            place(api, st, key, SIDE_SELL, o["code"], q, "逆指値", trigger=o["stop"], note=f"損切り（{o['side']}）")
    st["spent"] = spent


def job_gapdown(api, od, st, halt=None):
    if halt:
        log("  窓あけ下げ：停止中なので買わない"); return
    gd = od.get("gapdown")
    if not gd:
        log("  窓あけ下げ：対象期間ではない"); return
    if api.mode == "dry":
        log(f"  [練習] 窓あけ下げ：監視 {len(gd['watch'])}銘柄の気配を見て、−5%以下を下げの大きい順に{gd['max_n']}銘柄まで寄指"); return
    hits = []
    for w in gd["watch"]:
        try:
            b = api.board(w["code"])
        except Exception as e:
            log(f"  気配の取得に失敗 {w['code']}：{e}"); continue
        # kabuステーションAPIは Bid/Ask の名前が一般と逆：BidPrice＝最良「売」気配、AskPrice＝最良「買」気配（公式資料の注記）。
        # 2026-12-06：売り気配を見るので BidPrice に直した。寄り前の値（特別気配）が入るかは verify で確かめること
        ask = b.get("BidPrice") or b.get("CurrentPrice")
        if ask and ask <= w["limit"]:
            hits.append((ask / w["prev_close"] - 1, w))
        time.sleep(0.12)                                             # APIの回数制限への配慮
    hits.sort(key=lambda z: z[0])
    for g, w in hits[:gd["max_n"]]:
        key = f"gd-{w['code']}"
        if key in st["sent"] or not w["qty"]:
            continue
        w2 = dict(w, side="gapdown", price=w["limit"], est=w["prev_close"])
        bad = sane(w2, od["limits"])
        if bad or w["limit"] > w["prev_close"] * (1 - gd["gap"]) + 0.5 or w["limit"] * w["qty"] > max_order(od["limits"], "gapdown"):
            log(f"  見送り（{bad or '指値か金額が条件の外'}）：{w['code']}"); continue
        place(api, st, key, SIDE_BUY, w["code"], w["qty"], "寄指", price=w["limit"], note=f"窓あけ下げ（気配 {g * 100:+.1f}%）")


def job_after(api, od, st, halt=None):
    """寄りで約定した買いに、損切りの逆指値を付ける（買値から計算）。"""
    if api.mode == "dry":
        log("  [練習] 約定した買いに損切りの逆指値を付ける（新高値−6%・IR/リバウンド−10%・IPO/窓あけ下げ−15%）"); return
    # 2026-12-06：IPO・窓あけ下げの損切りを−10%→−15%に（forward_test2 の IPO_STOP・GD_STOP と同じ）
    stop_pct = {"newhigh": 0.06, "ipo": 0.15, "ir": 0.10, "rebound": 0.10, "gapdown": 0.15}
    side_of = {o["code"]: o.get("side") for o in od["orders"] if o["action"] == "buy"}
    side_of.update({w["code"]: "gapdown" for w in (od.get("gapdown") or {}).get("watch", [])})
    for p in api.positions() or []:
        code = p.get("Symbol"); sd = side_of.get(code)
        key = f"stop-new-{code}"
        if not sd or key in st["sent"] or sd == "kenri":
            continue
        px = p.get("Price"); qty = int(p.get("LeavesQty") or 0)
        if px and qty:
            place(api, st, key, SIDE_SELL, code, qty, "逆指値", trigger=round(px * (1 - stop_pct[sd])), note=f"損切り（新規・{sd}）")


def job_watch(api, od, st, halt=None):
    """利確の値段に届いたら、損切りの注文を取り消して成行で売る。"""
    tps = {o["code"]: o for o in od["orders"] if o["action"] == "hold" and o.get("tp")}
    if api.mode == "dry":
        log(f"  [練習] 利確の見張り：{len(tps)}銘柄"); return
    end = dt.datetime.now().replace(hour=15, minute=20)
    while dt.datetime.now() < end:
        for code, o in list(tps.items()):
            try:
                cur = api.board(code).get("CurrentPrice")
            except Exception:
                continue
            if cur and cur >= o["tp"] and f"tp-{code}" not in st["sent"]:
                try:
                    oid = st["sent"].get(f"hold-{code}-stop")
                    if oid:
                        api.cancel(oid); time.sleep(1)            # 取消が反映されてから売る
                    q = min(o["qty"], held_qty(api).get(code, 0))
                except Exception as e:  # noqa
                    log(f"  ！利確の準備に失敗 {code}：{e}"); continue
                if q <= 0:
                    continue
                r = place(api, st, f"tp-{code}", SIDE_SELL, code, q, "成行", note=f"利確（{o['tp']:,.0f}円に届いた）")
                if r is None and o.get("stop"):                  # 売れなかったら損切りを入れ直す（損切りなしで放置しない）
                    place(api, st, f"hold-{code}-stop", SIDE_SELL, code, q, "逆指値", trigger=o["stop"], note="損切りの入れ直し")
            time.sleep(0.2)
        time.sleep(30)


def job_close(api, od, st, halt=None):
    today = dt.date.today().isoformat()
    for o in od["orders"]:
        if o["action"] == "hold" and o.get("sell_close_on") == today and f"close-{o['code']}" not in st["sent"]:
            try:
                oid = st["sent"].get(f"hold-{o['code']}-stop")
                if oid:
                    api.cancel(oid); time.sleep(1)
                q = o["qty"] if api.mode == "dry" else min(o["qty"], held_qty(api).get(o["code"], 0))
            except Exception as e:  # noqa
                log(f"  ！手じまいの準備に失敗 {o['code']}：{e}"); continue
            if q <= 0:
                continue
            place(api, st, f"close-{o['code']}", SIDE_SELL, o["code"], q, "引成", note="時間で手じまい")


def job_test(api):
    """2026-12-15：注文を出すところの確かめ（verify 専用）。1306 を10口、今の値段の約8割の指値（約定しない値段）で買い注文を出し、
    注文の一覧で確かめてから取り消す。本番（live）では動かない。"""
    if api.mode != "verify":
        log("  テストの注文は verify（検証用）でしか出さない"); return
    b = api.board("1306") or {}
    ref = b.get("CurrentPrice") or b.get("PreviousClose") or 3000
    px = int(ref * 0.8 // 10 * 10)
    log(f"  テスト：1306 の今の値段 {ref}・指値 {px}円 で10口の買いを出して、すぐ取り消す")
    r = api.send(SIDE_BUY, "1306", 10, "指値", price=px, note="テストの注文")
    oid = (r or {}).get("OrderId")
    if not oid:
        log(f"  ！テストの注文が通らなかった：{r}"); return
    time.sleep(2)
    try:
        hit = [o for o in (api.orders() or []) if o.get("ID") == oid]
        log(f"  注文の一覧で確認：{'見つかった（状態 ' + str(hit[0].get('State')) + '）' if hit else '見つからない'}")
    except Exception as e:  # noqa
        log(f"  ！注文の一覧が取れなかった：{e}")
    try:
        log(f"  取消 → {api.cancel(oid)}")
    except Exception as e:  # noqa
        log(f"  ！取消に失敗：{e}（kabuステーションの画面で手で取り消してください）")
    log("  テスト終わり")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True, choices=["morning", "gapdown", "after", "watch", "close", "test"])
    ap.add_argument("--mode", default="dry", choices=["dry", "verify", "live"])
    a = ap.parse_args()
    # 2026-12-06：止めるのは新しい買いだけ。損切りの逆指値は「当日かぎり」で毎朝入れ直すので、以前のように全部止めると
    # 停止した日は保有株に損切りが入っていなかった。停止中でも損切り・約定後の損切り・利確・時間の手じまいは出す
    if a.job == "test":                                              # 2026-12-15：注文を出すところの確かめ（verify 専用）
        api = Kabus(a.mode)
        if a.mode != "verify":
            log("テストの注文は --mode verify のときだけ"); return
        try:
            api.login()
        except Exception as e:  # noqa
            log(f"!! test（verify）kabuステーションにつながらない（起動・ログインしていない？）：{e}"); raise SystemExit(1)
        log("== test（verify）"); job_test(api); return
    why = halted() if a.job in ("morning", "gapdown") else None
    if why:
        log(f"停止中：{why}。新しい買いは出さない（損切り・手じまいは出す）")
    od = load_orders()
    today = dt.date.today().isoformat()
    fd = str(od.get("for_date") or "")
    if fd != today:
        # 2026-12-07：夕方の自動更新が失敗して注文ファイルが古いままの日も、持っている株の損切り（当日かぎり）・利確・手じまいは出す。
        # 新しい買いだけ出さない。ただし未来の日付や、1週間より古いファイルは使わない
        try:
            age = (dt.date.fromisoformat(today) - dt.date.fromisoformat(fd)).days
        except ValueError:
            age = -1
        if not (0 < age <= 7):
            log(f"注文ファイルの日付が使えない（{fd}）。何もしない"); return
        why = why or f"注文ファイルが古い（{fd}の分。夕方の自動更新が失敗した可能性）"
        log(f"注意：{why}。新しい買いは出さない（損切り・利確・手じまいは出す）")
    if not verify_sig(od, a.mode):
        return
    api = Kabus(a.mode)
    try:
        api.login()
    except Exception as e:                                              # 2026-12-11：kabuステーションが起動していない朝も記録に残す
        log(f"!! {a.job}（{a.mode}）kabuステーションにつながらない（起動・ログインしていない？）：{e}")
        raise SystemExit(1)
    st = state()
    log(f"== {a.job}（{a.mode}）資金 {od['capital']:,.0f}円・注文 {len(od['orders'])}件")
    {"morning": job_morning, "gapdown": job_gapdown, "after": job_after, "watch": job_watch, "close": job_close}[a.job](api, od, st, halt=why)
    save(st)


if __name__ == "__main__":
    main()
