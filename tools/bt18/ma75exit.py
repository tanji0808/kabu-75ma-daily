import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
T=pd.read_pickle('ma75_sig_f.pkl'); T=T[T.fs>=40]
a=[];b=[];ys=[]
for q in T.itertuples():
    df=P[q.code]; c=df.Close.values; o=df.Open.values; D=df.index
    m25=df.Close.rolling(25).mean(); sd=df.Close.rolling(25).std(ddof=0); d1=(m25-sd).values; u1=(m25+sd).values
    t=D.get_loc(pd.Timestamp(q.signal)); e=t+1; buy=o[e]
    if not buy>0 or e+1>=len(c): continue
    width=buy-d1[t] if d1[t]<buy else buy*0.03; stop=None; ex=None
    for j in range(e,min(len(c),e+120)):
        if stop is None:
            if c[j]<d1[j]: ex=j; break
            if c[j]>=buy+width: stop=buy+width
        else:
            if c[j]<stop: ex=j; break
            if c[j]>u1[j]: stop=max(stop,u1[j])
    if ex is None or ex+1>=len(c): continue
    a.append(o[ex+1]/buy-1-0.002); b.append(c[ex]/buy-1-0.002); ys.append(q.signal[:4])
X=pd.DataFrame({'y':ys,'open':a,'close':b})
print('75日線（3つ全部）でロスカットで終わった',len(X),'件')
print('翌朝の寄りで売る',round(X.open.mean()*100,2),'% ／ 割った日の引けで売る',round(X.close.mean()*100,2),'%')
for a_,b_ in (('2008','2014'),('2014','2020'),('2020','2027')):
    s=X[(X.y>=a_)&(X.y<b_)]; print(a_,b_,round(s.open.mean()*100,2),round(s.close.mean()*100,2))
