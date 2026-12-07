"""手順7：k18 の中で、リポジトリのツールを 2008年からのデータで動かす（yfinance・JPXの代わりに prices.pkl と universe.csv）。
使い方: python3 step7.py newhigh|trail|ir|margin"""
import os, sys, pickle, runpy
import pandas as pd
os.chdir('/home/claude/k18'); sys.path.insert(0, '/home/claude/k18'); sys.path.insert(0, '/home/claude/k18/tools')
os.environ['K_DELISTED'] = '1'; os.environ['BT_PERIOD'] = '19y'
P = pickle.load(open('/home/claude/jqp/prices.pkl', 'rb'))
import kabu_75ma_search as k
U = pd.read_csv('/home/claude/bt18/universe.csv', dtype=str).code.tolist()
h = pd.read_csv('data/jq/master_history.csv.gz', dtype=str).sort_values('Date').drop_duplicates('Code', keep='last')
h['c4'] = h.Code.str[:4]; h = h.drop_duplicates('c4', keep='last').set_index('c4')
M = pd.DataFrame({'コード': U, '銘柄名': [h.CoName.get(c, '') for c in U], '業種': [h.S33Nm.get(c, '') for c in U]})
k.load_prime_list = lambda: M.copy()
k.download_prices = lambda codes, period='1y': {c: P[c].copy() for c in codes if c in P}
import types; yf=types.ModuleType('yfinance'); sys.modules['yfinance']=yf
def _dl(t, *a, **kw):
    assert t == '1306.T', t
    return P['1306'][['Open', 'High', 'Low', 'Close', 'Volume']].copy()
yf.download = _dl
job = sys.argv[1]
if job == 'newhigh':
    runpy.run_path('newhigh_candidates.py', run_name='__main__')
elif job == 'trail':
    runpy.run_path('tools/nh_trail_freq.py', run_name='__main__')
elif job == 'ir':
    src = open('tools/ir_events.py').read().replace('if dt < "2016-12-01":', 'if dt < "2008-05-01":')
    assert 'if dt < "2008-05-01":' in src
    exec(compile(src, 'tools/ir_events.py', 'exec'), {'__name__': '__main__', '__file__': '/home/claude/k18/tools/ir_events.py'})
elif job == 'margin':
    runpy.run_path('tools/margin_pl.py', run_name='__main__')
