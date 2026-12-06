import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
T=pd.read_pickle('ma75_sig_f.pkl'); T['net']=T.ret-0.002
f1=[];f2=[];f3=[]
cache={}
for q in T.itertuples():
    if q.code not in cache:
        c=P[q.code].Close; m=c.rolling(75).mean(); cache[q.code]=(c,m,(c<m).astype(float).rolling(60).mean())
    c,m,bf=cache[q.code]; t=c.index.get_loc(pd.Timestamp(q.signal))
    f1.append(t>=140 and m.iloc[t-1]<m.iloc[t-61])            # 75日線が3か月前より下（下向きだった）
    f2.append(t>=140 and bf.iloc[t-1]>=0.8)                    # 直近3か月の8割以上の日が75日線の下
    f3.append(t>=140 and c.iloc[t]<c.iloc[t-60])               # 株価が3か月前より安い
T['下向き']=f1; T['下にいた']=f2; T['3か月前より安い']=f3
def rep(nm,x):
    P3=[x[(x.y>=a)&(x.y<b)].net.mean()*100 for a,b in (('2008','2014'),('2014','2020'),('2020','2027'))]
    print(f'{nm:34s} 件{len(x):6d} 1回平均{x.net.mean()*100:+.2f}% 勝率{(x.net>0).mean()*100:.0f}% 3期間 '+'/'.join(f'{v:+.2f}' for v in P3))
T['y']=T.entry.str[:4]
for base,nmb in ((T,'全部'),(T[T.fs>=40],'3つ全部（今の候補）')):
    rep(nmb,base)
    for k in ('下向き','下にいた','3か月前より安い'):
        rep(f'  {nmb}＋{k}',base[base[k]]); rep(f'  {nmb}＋{k}ではない',base[~base[k]])
