import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb')); cal=P['1306'].loc['2008-08-25':'2010-03-31'].index
R=pd.read_pickle('ma75_lehman.pkl')
C=pd.DataFrame({c:P[c].Close for c in R.code.unique()}).reindex(cal).ffill()
def path(k):
    unit=1e6*k; real=pd.Series(0.0,index=cal); unre=pd.Series(0.0,index=cal); expo=pd.Series(0.0,index=cal)
    for r in R.itertuples():
        sh=unit/r.buy
        held=(cal>=r.entry)&(cal<r.exit)
        unre[held]+=sh*(C[r.code][held]-r.buy)
        expo[held]+=unit
        real[cal>=r.exit]+=unit*r.ret
    eq=1e7+real+unre
    ratio=(eq/expo.replace(0,np.nan))
    return eq,ratio,expo
out=[]
for k in (1.6,1.7,1.8):
    eq,ratio,expo=path(k)
    dd=(eq-eq.cummax()).min()
    out.append(dict(倍率=k,建玉の最大=expo.max()/1e4,資金の最低=eq.min()/1e4,最低の日=eq.idxmin().date(),最大の落ち込み=dd/1e4,維持率の最低=ratio.min()*100,維持率20未満の日数=int((ratio<0.20).sum()),維持率25未満=int((ratio<0.25).sum()),維持率30未満=int((ratio<0.30).sum()),最初に20割れ=(ratio[ratio<0.2].index.min().date() if (ratio<0.2).any() else '-'),最後の資金=eq.iloc[-1]/1e4))
D=pd.DataFrame(out); pd.set_option('display.width',250); print(D.round(1).to_string(index=False))
