"""2026-12-16：株価の取り元（yfinance）と J-Quants を、指定した銘柄で比べる（ハーモニック・ドライブの株価ずれの調査）。"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yfinance as yf
codes = (os.environ.get("CODES") or "6324").split(",")
for c in codes:
    for adj in (False, True):
        d = yf.download(f"{c}.T", period="1y", interval="1d", auto_adjust=adj, progress=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        print(f"== yfinance {c} auto_adjust={adj} 行数{len(d)}")
        print(d.tail(18)[["Open", "High", "Low", "Close", "Volume"]].round(1).to_string())
        print("  半年の高値", round(float(d.Close.tail(126).max()), 1), d.Close.tail(126).idxmax())
    try:
        t = yf.Ticker(f"{c}.T")
        print("  splits:", t.splits.tail(5).to_dict(), " actions:", t.actions.tail(5).to_string())
    except Exception as e:
        print("  splits の取得に失敗", e)
    import tools.jquants_fetch as jf
    st, rows, msg = jf.call("/equities/bars/daily", code=c, **{"from": "2026-10-01"})
    j = pd.DataFrame(rows)
    print(f"== J-Quants {c} st={st} 行数{len(j)} 列{list(j.columns)[:16]}")
    if len(j):
        print(j.tail(18).to_string())
