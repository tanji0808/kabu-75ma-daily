import pandas as pd,numpy as np
V=pd.read_pickle('val.pkl'); T=pd.read_pickle('ma200_sig.pkl')
d=pd.to_datetime(T.signal)
def get(k):
    M=V[k]; idx=M.index.get_indexer(d,method='ffill'); out=np.full(len(T),np.nan)
    for i,(ix,c) in enumerate(zip(idx,T.code)):
        if ix>=0 and c in M.columns: out[i]=M[c].values[ix]
    return out
for k in ['PBR','FS','DY','PREL']: T[k]=get(k)
T['fs']=(T.PBR<1.07)*20+(T.FS>=6)*20+(T.DY>=2.3)*10+(T.PREL<0.95)*10
T['net']=T.ret-0.002; T['y']=T.entry.str[:4]
T.to_pickle('ma200_sig_f.pkl')
g=T.groupby('fs').net.agg(['count','mean']); g['mean']=(g['mean']*100).round(2); print(g.T.to_string())
for th in (0,20,30,40,50,60):
    x=T[T.fs>=th]; P=lambda a,b:x[(x.y>=a)&(x.y<b)].net.mean()*100
    print(f'点数{th}以上 件{len(x):6d} 1回平均{x.net.mean()*100:+.2f}% 勝率{(x.net>0).mean()*100:.0f}% 3期間 {P("2008","2014"):+.2f}/{P("2014","2020"):+.2f}/{P("2020","2027"):+.2f}% 2008:{x[x.y=="2008"].net.mean()*100:+.2f}% マイナス年{(x.groupby("y").net.mean()<0).sum()}')
