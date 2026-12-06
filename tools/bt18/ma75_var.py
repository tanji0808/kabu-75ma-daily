import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
U=set(pd.read_csv('universe.csv',dtype=str).iloc[:,0])
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); return 100-100/(1+u/v)
T={k:[] for k in ('今のルール','急騰も買う','75日線割れで売る')}
for code in U:
    df=P.get(code)
    if df is None or len(df)<120: continue
    c=df.Close; o=df.Open; v=df.Volume
    m75=c.rolling(75).mean(); m25=c.rolling(25).mean(); sd=c.rolling(25).std(ddof=0); d1=(m25-sd).values; u1=(m25+sd).values
    r=rsi(c); up5=c/c.shift(5)-1; vol20=v.rolling(20).mean()
    base=(c>m75)&(c.shift(1)<=m75.shift(1))&(vol20>=5e5)
    calm=(up5<=0.03)&(r<=60)
    C=c.values;O=o.values;M=m75.values;dates=df.index
    for var,sig in (('今のルール',base&calm),('急騰も買う',base),('75日線割れで売る',base&calm)):
        busy=-1
        for t in np.where(sig.values)[0]:
            if t<=busy or t+1>=len(C): continue
            e=t+1; buy=O[e]; ex=None
            if var=='75日線割れで売る':
                for j in range(e,min(len(C),e+120)):
                    if C[j]<M[j]: ex=j; break
            else:
                width=buy-d1[t] if d1[t]<buy else buy*0.03; lock=stop=None
                for j in range(e,min(len(C),e+120)):
                    if stop is None:
                        if C[j]<d1[j]: ex=j; break
                        if C[j]>=buy+width: lock=stop=buy+width
                    else:
                        if C[j]<stop: ex=j; break
                        if C[j]>u1[j]: stop=max(stop,u1[j])
            if ex is None:
                ex=min(len(C),e+120)-1
                if ex==len(C)-1 and e+120>len(C): continue
                px=C[ex]; xi=ex
            else:
                xi=ex+1
                if xi>=len(C): continue
                px=O[xi]
            T[var].append((dates[e],dates[xi],px/buy-1-0.002,v.values[t]))
            busy=xi
import pickle as pk; pk.dump(T,open('ma75_var_raw.pkl','wb'))
res=[]
for var,L in T.items():
    X=pd.DataFrame(L,columns=['entry','exit','ret','vol']).sort_values(['entry','vol'],ascending=[True,False])
    open_=[];rows=[]
    for r in X.itertuples():
        open_=[q for q in open_ if q>r.entry]
        if len(open_)>=10: continue
        open_.append(r.exit); rows.append(r)
    R=pd.DataFrame(rows); R['pnl']=1e6*R.ret
    d=R.groupby('exit').pnl.sum().sort_index(); eq=d.cumsum(); y=d.groupby(d.index.year).sum()
    P3=lambda a,b:round(R[(R.exit>=a)&(R.exit<b)].pnl.sum()/1e4)
    res.append(dict(やり方=var,回数=len(R),勝率=round((R.pnl>0).mean()*100),合計=round(R.pnl.sum()/1e4),年平均=round(R.pnl.sum()/1e4/18.3),落込=round((eq-eq.cummax()).min()/1e4),負け年=int((y<0).sum()),リーマン=P3('2008-09-01','2009-04-01'),期1=P3('2008','2014'),期2=P3('2014','2020'),期3=P3('2020','2027')))
    R.to_pickle(f'ma75_{var}.pkl')
pd.set_option('display.width',250); print(pd.DataFrame(res).to_string(index=False))
