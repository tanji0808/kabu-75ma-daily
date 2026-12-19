# 2026-12-19：75日線の売り方で「幅」（買値−−1σ）が大きい時の検証用。2種類の合図：
#  idle＝空いたお金の75日線の候補（ma75slow.pkl と同じ）、brk＝75日線ブレイク候補の「本日突破」（kabu_75ma_search.screen と同じ条件）
import pandas as pd,numpy as np,pickle,sys
sys.path.insert(0,'/home/user/kabu-75ma-daily')
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
U=set(pd.read_csv('/home/claude/bt18/universe.csv',dtype=str).iloc[:,0])
rows=[]
for code in U:
    df=P.get(code)
    if df is None or len(df)<200: continue
    c=df.Close.astype(float); h=df.High.astype(float); l=df.Low.astype(float); v=df.Volume.astype(float)
    ma=c.rolling(75).mean(); m25=c.rolling(25).mean()
    below=(c<ma).astype(float)
    br=below.shift(5).rolling(55).mean()          # [t-60, t-5)
    hi=h.rolling(121).max(); lo=l.rolling(121).min()
    v20=v.shift(1).rolling(20).mean()
    sig=((v>=5e5)&(ma.shift(60)/ma-1>=0.02)&(br>=0.75)&(1-lo/hi>=0.15)&(c>ma)&(c.shift(1)<=ma.shift(1))&(c/ma-1<=0.03)
         &(m25>m25.shift(5))&(v/v20>=1.5))
    D=df.index
    for t in np.where(sig.values)[0]:
        if t+1>=len(c) or D[t]<pd.Timestamp('2008-05-01'): continue
        rows.append(dict(code=code,signal=D[t],kind='brk'))
B=pd.DataFrame(rows)
I=pd.read_pickle('ma75slow.pkl')[['code','signal']].assign(kind='idle')
A=pd.concat([I,B]).reset_index(drop=True); A.to_pickle('wide_sig.pkl')
print(A.kind.value_counts().to_string())
