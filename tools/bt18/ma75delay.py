import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
T=pd.read_pickle('ma75_sig_f.pkl'); T=T[T.fs>=40]
res={k:[] for k in range(0,6)}
for q in T.itertuples():
    df=P[q.code]; c=df.Close.values; o=df.Open.values; D=df.index; m75=df.Close.rolling(75).mean().values
    m25=df.Close.rolling(25).mean(); sd=df.Close.rolling(25).std(ddof=0); d1=(m25-sd).values; u1=(m25+sd).values
    t=D.get_loc(pd.Timestamp(q.signal))
    for k in range(0,6):
        e=t+1+k
        if e+1>=len(c): continue
        if k>0 and not (c[e-1]>m75[e-1]): continue   # 前日の終値がまだ75日線より上なら買う
        buy=o[e]
        if not buy>0: continue
        width=buy-d1[e-1] if d1[e-1]<buy else buy*0.03; stop=None; ex=None
        for j in range(e,min(len(c),e+120)):
            if stop is None:
                if c[j]<d1[j]: ex=j; break
                if c[j]>=buy+width: stop=buy+width
            else:
                if c[j]<stop: ex=j; break
                if c[j]>u1[j]: stop=max(stop,u1[j])
        if ex is None:
            if e+120>len(c): continue
            px=c[e+119]
        else:
            xi=min(ex+1,len(c)-1); px=o[xi] if o[xi]>0 else c[ex]
        res[k].append((q.signal[:4],px/buy-1-0.002))
for k,v in res.items():
    R=pd.DataFrame(v,columns=['y','r'])
    P3=[R[(R.y>=a)&(R.y<b)].r.mean()*100 for a,b in (('2008','2014'),('2014','2020'),('2020','2027'))]
    print(f'抜けてから{k}日後に買う 件{len(R):5d} 1回平均{R.r.mean()*100:+.2f}% 勝率{(R.r>0).mean()*100:.0f}% 3期間 '+'/'.join(f'{x:+.2f}' for x in P3))
