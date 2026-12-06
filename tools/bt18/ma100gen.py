import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
U=set(pd.read_csv('universe.csv',dtype=str).iloc[:,0])
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); return 100-100/(1+u/v)
L=[]
for code in U:
    df=P.get(code)
    if df is None or len(df)<150: continue
    c=df.Close; o=df.Open; v=df.Volume
    m75=c.rolling(100).mean(); m25=c.rolling(25).mean(); sd=c.rolling(25).std(ddof=0); d1=(m25-sd).values; u1=(m25+sd).values
    sig=(c>m75)&(c.shift(1)<=m75.shift(1))&(v.rolling(20).mean()>=5e5)&(c/c.shift(5)-1<=0.03)&(rsi(c)<=60)
    tv=(c*v).rolling(20).mean().values
    C=c.values;O=o.values;D=df.index
    for t in np.where(sig.values)[0]:
        if t+1>=len(C) or D[t]<pd.Timestamp('2008-05-01'): continue
        e=t+1; buy=O[e]
        if not buy>0: continue
        width=buy-d1[t] if d1[t]<buy else buy*0.03; stop=None; ex=None
        for j in range(e,min(len(C),e+120)):
            if stop is None:
                if C[j]<d1[j]: ex=j; break
                if C[j]>=buy+width: stop=buy+width
            else:
                if C[j]<stop: ex=j; break
                if C[j]>u1[j]: stop=max(stop,u1[j])
        if ex is None:
            if e+120>len(C): continue
            xi=e+119; px=C[xi]
        else:
            xi=min(ex+1,len(C)-1); px=O[xi] if O[xi]>0 else C[ex]
        L.append(dict(code=code,signal=D[t].strftime('%Y-%m-%d'),entry=D[e].strftime('%Y-%m-%d'),exit=D[xi].strftime('%Y-%m-%d'),ret=px/buy-1,prio=-(v.iloc[t]/max(v.iloc[t-20:t].mean(),1)),side='MA',cost=0.002,tv20=tv[t],mult=1.0,capx=1.0))
T=pd.DataFrame(L).sort_values('entry'); T.to_pickle('ma100_sig.pkl')
y=T.groupby(T.entry.str[:4]).ret.agg(['count','mean'])
print(len(T),'平均',round(T.ret.mean()*100,2),'勝率',round((T.ret>0).mean()*100)); print((y.assign(mean=y['mean']*100).round(2)).T.to_string())
