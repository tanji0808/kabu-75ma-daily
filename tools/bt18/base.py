"""18年検証のデータ（J-Quants 2008年〜）。"""
import os, sys, pickle, bisect
import numpy as np, pandas as pd
os.chdir('/home/claude/k18'); sys.path.insert(0,'/home/claude/k18')
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
TPX=pd.read_csv('data/jq/topix.csv.gz',index_col='Date',parse_dates=True).C.astype(float)
TD=TPX.index; TDS=TD.strftime('%Y-%m-%d').tolist(); TDI={d:i for i,d in enumerate(TDS)}
MAC=pd.read_csv('data/macro.csv.gz',index_col=0,parse_dates=True)
def bd_add(d,n):
    """営業日 d から n 営業日あと（TOPIXの日付で数える）"""
    i=TDI.get(d)
    if i is None: i=bisect.bisect_left(TDS,d)
    j=min(i+n,len(TDS)-1); return TDS[j]
_A={}
def arr(code):
    a=_A.get(code)
    if a is None:
        df=P[code]; a={'d':df.index.strftime('%Y-%m-%d').tolist(),'o':df.Open.to_numpy(float),'h':df.High.to_numpy(float),'l':df.Low.to_numpy(float),'c':df.Close.to_numpy(float),'v':df.Volume.to_numpy(float)}
        a['i']={d:i for i,d in enumerate(a['d'])}; _A[code]=a
    return a
def fixed_exit(a,e,ent,stop=None,tp=None,hold=1,at_open=True,trail=None):
    """e＝買った日の位置、ent＝買値。損切り・利確は日中の値で判定（同じ日なら損切りが先）。窓をあけたらその日の始値。
    hold＝買った日を1日目として何日目の引けで売るか。戻り値 (ret, 売った日の位置)"""
    o,h,l,c=a['o'],a['h'],a['l'],a['c']; n=len(c)
    for k in range(hold):
        i=e+k
        if i>=n: return c[n-1]/ent-1, n-1
        sl=ent*(1-stop) if stop else None; tg=ent*(1+tp) if tp else None
        if k>0 or not at_open:
            pass
        if k>0:
            if sl is not None and o[i]<=sl: return o[i]/ent-1, i
            if tg is not None and o[i]>=tg: return o[i]/ent-1, i
        if sl is not None and l[i]<=sl: return -stop, i
        if tg is not None and h[i]>=tg: return tp, i
    i=min(e+hold-1,n-1); return c[i]/ent-1, i
