import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
A=pd.read_pickle('/home/claude/pre/wide_sig.pkl')
pre={}
for code in A.code.unique():
    df=P[code]; c=df.Close.to_numpy(float); m25=df.Close.rolling(25).mean(); sd=df.Close.rolling(25).std(ddof=0)
    pre[code]=(df.index,df.Open.to_numpy(float),c,(m25-sd).to_numpy(),(m25+sd).to_numpy())
def sim(code,sig,floor=None,lcap=None,slow=15):
    D,o,c,d1,u1=pre[code]; t=D.get_loc(sig); e=t+1
    if e+1>=len(c): return None
    buy=o[e]
    if not buy>0: return None
    width=buy-d1[t] if d1[t]<buy else buy*0.03
    ld=min(width,buy*lcap) if lcap else width
    stop=None
    for j in range(e,min(len(c),e+120)):
        if stop is None:
            fl=max(d1[j],buy*(1-floor)) if floor else d1[j]
            if c[j]<fl: break
            if c[j]>=buy+ld: stop=buy+ld
            elif slow and j-e>=slow: break
        else:
            if c[j]<stop: break
            if c[j]>u1[j]: stop=max(stop,u1[j])
    else:
        if j+1>=len(c): return None
    if j+1>=len(c): return None
    return o[j+1]/buy-1-0.002, j+1-e, width/buy
V={'今のルール':{}}
for x in (0.05,0.07,0.10,0.15):
    V[f'損切り上限{int(x*100)}%']=dict(floor=x)
    V[f'②の線上限{int(x*100)}%']=dict(lcap=x)
    V[f'両方{int(x*100)}%']=dict(floor=x,lcap=x)
R={}
for nm,kw in V.items():
    out=[sim(q.code,q.signal,**kw) for q in A.itertuples()]
    R[nm]=out
base=R['今のルール']
W=np.array([b[2] if b else np.nan for b in base])
for kind in ('idle','brk'):
    m=(A.kind==kind).values
    print(f'\n######## {"空いたお金の75日線の候補" if kind=="idle" else "75日線ブレイク候補（本日突破）"}')
    wb=pd.cut(pd.Series(W[m]),[0,0.05,0.10,0.15,0.2,9]).value_counts().sort_index()
    print('幅（買値に対して）の分布:',' / '.join(f'{k}:{v}' for k,v in wb.items()))
    for nm,out in R.items():
        x=[(a,b,w) for (k,a_),w in zip(enumerate(out),W) if m[k] and a_ is not None for a,b,_ in [a_]]
        r=np.array([a for a,_,_ in x]); d=np.array([b for _,b,_ in x]); w=np.array([w_ for _,_,w_ in x])
        yrs=A[m].signal.dt.year.values
        s=f'{nm:12s} {len(r)}回 1回{r.mean()*100:+.2f}% 勝率{(r>0).mean()*100:.0f}% {d.mean():.1f}日 1日{r.sum()/d.sum()*100:+.3f}% 最悪{r.min()*100:.0f}%'
        bs=' | 幅別 '+' '.join(f'{lab}:{r[(w>=a)&(w<b)].mean()*100:+.2f}%' for lab,a,b in (('<5%',0,.05),('5-10',.05,.10),('10-15',.10,.15),('15%+',.15,9)) if ((w>=a)&(w<b)).sum())
        print(s+bs)
pickle.dump((A,R),open('wide_res.pkl','wb'))
