"""株式分割・併合の調整（2026-12-03 追加）。

株価（yfinance・J-Quants の調整済み株価）は分割のあとの株数の単位にそろっているが、
決算の1株あたりの数字（EPS・BPS・予想EPS・配当）と株数・信用残の株数は、開示した時点の単位のまま。
分割の前の開示を使うと、PBR・PER が分割の比率だけ小さく出る（日本ハム 1→3分割で PBR 0.36倍と出ていた）。

data/jq/splits.csv.gz（Date, Code, AdjFactor：J-Quants の日足の調整係数。1→3分割なら 0.3333）を使い、
その日付より後にあった分割の係数を掛けて、今の株数の単位にそろえる。18年の検証（jqp/adjust_data.py）と同じやり方。
"""
import os
import numpy as np
import pandas as pd

PATH = "data/jq/splits.csv.gz"
_cache = None

PER_SHARE = ["EPS", "BPS", "FEPS", "NxFEPS", "DivAnn", "FDivAnn", "NxFDivAnn"]
SHARES = ["ShOutFY", "TrShFY"]
MARGIN_VOL = ["ShrtVol", "LongVol", "ShrtStdVol", "LongStdVol", "ShrtNegVol", "LongNegVol"]


def table() -> dict:
    """銘柄コード（4桁）→ (日付の配列, 係数の配列)。"""
    global _cache
    if _cache is None:
        _cache = {}
        if os.path.exists(PATH):
            s = pd.read_csv(PATH, dtype={"Code": str, "Date": str})
            s = s[pd.to_numeric(s["AdjFactor"], errors="coerce").fillna(1.0) != 1.0]
            for c, g in s.sort_values("Date").groupby(s["Code"].str[:4]):
                _cache[c] = (g["Date"].str[:10].to_numpy(), g["AdjFactor"].astype(float).to_numpy())
    return _cache


def mult(codes, dates) -> np.ndarray:
    """各行（銘柄・日付）について、その日付より後の分割の係数の積（分割がなければ 1）。"""
    t = table()
    codes = pd.Series(codes).astype(str).str[:4].to_numpy()
    dates = pd.Series(dates).astype(str).str[:10].to_numpy()
    out = np.ones(len(codes))
    groups = pd.Series(np.arange(len(codes))).groupby(codes).indices
    for c in set(groups) & set(t):
        idx = groups[c]
        sd, f = t[c]
        tail = np.append(np.cumprod(f[::-1])[::-1], 1.0)        # k番目以降の係数の積
        out[idx] = tail[np.searchsorted(sd, dates[idx], side="right")]
    return out


def adjust_fins(df: pd.DataFrame) -> pd.DataFrame:
    """決算の表（数値の列は数値にしてあること）を今の株数の単位にそろえる。"""
    if not len(df) or not table():
        return df
    m = mult(df["Code"], df["DiscDate"])
    # 開示の日付だけでは足りない例：分割のあとに出た「前の期の訂正」は分割前の単位のまま（山九・三井住友FG）、
    # 分割の前の開示がすでに分割後の単位で出ていることもある。その開示の発行済株式数を見て、今の株数に近くなる係数を選ぶ
    sh = pd.to_numeric(df.get("ShOutFY"), errors="coerce") if "ShOutFY" in df else None
    if sh is not None:
        t = table()
        code4 = df["Code"].astype(str).str[:4].to_numpy()
        groups = pd.Series(np.arange(len(code4))).groupby(code4).indices
        for c in set(groups) & set(t):
            idx = groups[c]
            g = df.iloc[idx]
            s_ = sh.iloc[idx].to_numpy(float)
            ok = np.isfinite(s_) & (s_ > 0)
            if not ok.any():
                continue
            # 今の株数：いちばん新しい期間（CurPerEn）の開示の株数を、そのあとの分割で直したもの
            per = g["CurPerEn"].astype(str).to_numpy() if "CurPerEn" in g else g["DiscDate"].astype(str).to_numpy()
            j = max(np.nonzero(ok)[0], key=lambda i: (per[i], str(g["DiscDate"].iloc[i])))
            now = s_[j] / m[idx[j]]
            f = t[c][1]
            cands = {1.0}
            for a in range(len(f)):                       # 連続した分割の組み合わせの積（どの分割の前後か）
                for b in range(a, len(f)):
                    cands.add(float(np.prod(f[a:b + 1])))
            for i_, row in enumerate(idx):
                if not ok[i_]:
                    continue
                err = lambda k: abs(np.log(s_[i_] / k / now))
                best = min(cands, key=err)
                if err(m[row]) > np.log(1.3) and err(best) < np.log(1.15):
                    m[row] = best
    if (m != 1).any():
        for c in PER_SHARE:
            if c in df:
                df[c] = pd.to_numeric(df[c], errors="coerce") * m
        for c in SHARES:
            if c in df:
                df[c] = pd.to_numeric(df[c], errors="coerce") / m
    return df


def adjust_margin(df: pd.DataFrame) -> pd.DataFrame:
    """信用残の表（数値の列は数値にしてあること）の株数を今の単位にそろえる。"""
    if not len(df) or not table():
        return df
    m = mult(df["Code"], df["Date"])
    if (m != 1).any():
        for c in MARGIN_VOL:
            if c in df:
                df[c] = pd.to_numeric(df[c], errors="coerce") / m
    return df


def read_margin(**kw) -> pd.DataFrame:
    """data/jq/margin_interest.csv.gz を読み、株数の列を数値にして分割を調整して返す。"""
    m = pd.read_csv("data/jq/margin_interest.csv.gz", dtype={"Code": str, "Date": str}, **kw)
    # 2026-12-05：優先株の行（コードの5桁目が0以外。伊藤園・日本航空・ANA・ソフトバンクなど）は、
    # 4桁にまとめると普通株と同じ銘柄の同じ週に2行になり、買い残・売り残が混ざるので除く
    m = m[m["Code"].astype(str).str.len().ne(5) | m["Code"].astype(str).str.endswith("0")]
    for c in MARGIN_VOL:
        if c in m:
            m[c] = pd.to_numeric(m[c], errors="coerce")
    return adjust_margin(m)


FIXED_PRICES: list = []      # fix_prices で直した (コード, 日付, 係数)。data_check が表示する


def fix_prices(prices: dict) -> list:
    """2026-12-05：yfinance の株価が株式分割を反映していない例があった（しまむら 2026-02-19 の1→3分割：
    分割前の株価が約1万円のままで「今年−66%」と出て、年末の反発の候補の1位になっていた）。
    分割の日の始値÷前の日の終値が分割の係数に近い（＝株価が分割の分だけ飛んでいる）ときは、
    その日より前の株価に係数を掛け、出来高を係数で割って、今の株数の単位にそろえる。"""
    t = table()
    out = []
    for c, df in list(prices.items()):
        if c not in t or df is None or len(df) < 2:
            continue
        idx = pd.to_datetime(df.index)
        idx = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
        for d, f in zip(*t[c]):
            if 0.8 <= f <= 1.25:
                continue
            # yfinance では飛びが分割の日の前の営業日に入っていることがある（しまむら：分割 2/19・株価の飛び 2/18）ので、前後2営業日まで見る
            i0 = int(np.searchsorted(idx, pd.Timestamp(d)))
            best = None
            for i in range(max(1, i0 - 2), min(len(df), i0 + 3)):
                pc, op = float(df["Close"].iloc[i - 1]), float(df["Open"].iloc[i])
                if pc > 0 and op > 0:
                    e = abs(np.log(op / pc / f))
                    if e < np.log(1.25) and (best is None or e < best[0]):
                        best = (e, i)
            if best is None:
                continue
            i = best[1]
            df = df.copy()
            for col in ("Open", "High", "Low", "Close", "Adj Close"):
                if col in df:
                    df.iloc[:i, df.columns.get_loc(col)] = df[col].iloc[:i].astype(float) * f
            if "Volume" in df:
                df.iloc[:i, df.columns.get_loc("Volume")] = df["Volume"].iloc[:i].astype(float) / f
            prices[c] = df
            out.append((c, str(d)[:10], float(f)))
    FIXED_PRICES.extend(out)
    return out
