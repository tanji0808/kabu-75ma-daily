import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
U=set(pd.read_csv('universe.csv',dtype=str).iloc[:,0])
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); return 100-100/(1+u/v)
L=[]
def run_exit(C,O,d1,u1,t,e):
    buy=O[e]; width=buy-d1[t] if d1[t]<buy else buy*0.03; stop=None; lock=None
    for j in range(e,min(len(C),e+120)):
        if stop is None:
            if C[j]<d1[j]: return j+1,buy
            if C[j]>=buy+width: lock=stop=buy+width
        else:
            if C[j]<stop: return j+1,buy
            if C[j]>u1[j]: stop=max(stop,u1[j])
    if e+120<=len(C): return e+119,buy
    return None,buy
for code in U:
    df=P.get(code)
    if df is None or len(df)<120: continue
    c=df.Close; o=df.Open; v=df.Volume
    m75=c.rolling(75).mean(); m25=c.rolling(25).mean(); sd=c.rolling(25).std(ddof=0); d1=(m25-sd).values; u1=(m25+sd).values
    r=rsi(c); up5=c/c.shift(5)-1; vol20=v.rolling(20).mean()
    sig=(c>m75)&(c.shift(1)<=m75.shift(1))&(vol20>=5e5)&(up5<=0.03)&(r<=60)
    C=c.values;O=o.values;M=m75.values;dates=df.index; V=v.values
    busy=-1
    for t in np.where(sig.values)[0]:
        if t<=busy or t+1>=len(C): continue
        wave=1; tt=t
        while True:
            e=tt+1; xi,buy=run_exit(C,O,d1,u1,tt,e)
            if xi is None or xi>=len(C): busy=10**9; break
            px=O[xi] if xi<len(C) else C[-1]
            L.append((wave,dates[e],dates[xi],px/buy-1-0.002,V[t]))
            busy=xi
            if wave>=3: break
            # 買い直し：売ってから60営業日以内に、75日線より上で終値が+1σを上抜け直した日
            nx=None
            for j in range(xi,min(len(C)-1,xi+60)):
                if C[j]>u1[j] and C[j-1]<=u1[j-1] and C[j]>M[j]: nx=j; break
            if nx is None: break
            wave+=1; tt=nx
X=pd.DataFrame(L,columns=['wave','entry','exit','ret','vol'])
def port(X):
    X=X.sort_values(['entry','wave','vol'],ascending=[True,True,False]); open_=[];rows=[]
    for r in X.itertuples():
        open_=[q for q in open_ if q>r.entry]
        if len(open_)>=10: continue
        open_.append(r.exit); rows.append(r)
    R=pd.DataFrame(rows); R['pnl']=1e6*R.ret
    d=R.groupby('exit').pnl.sum().sort_index(); eq=d.cumsum(); y=d.groupby(d.index.year).sum()
    P3=lambda a,b:round(R[(R.exit>=a)&(R.exit<b)].pnl.sum()/1e4)
    return dict(回数=len(R),勝率=round((R.pnl>0).mean()*100),合計=round(R.pnl.sum()/1e4),落込=round((eq-eq.cummax()).min()/1e4),負け年=int((y<0).sum()),リーマン=P3('2008-09-01','2009-04-01'),期1=P3('2008','2014'),期2=P3('2014','2020'),期3=P3('2020','2027'))
print(X.groupby('wave').ret.agg(['size','mean',lambda s:(s>0).mean()]).round(3))
res=[dict(やり方='第一波だけ（今）',**port(X[X.wave==1])),dict(やり方='第二波まで',**port(X[X.wave<=2])),dict(やり方='第三波まで',**port(X))]
pd.set_option('display.width',250); print(pd.DataFrame(res).to_string(index=False))
# 波ごとのリーマン期の成績
Y=X[(X.exit>='2008-09-01')&(X.exit<'2009-04-01')]; print(Y.groupby('wave').ret.agg(['size','mean',lambda s:(s>0).mean()]).round(3))
A=pd.read_pickle('ma75_今のルール.pkl')
B=X[X.wave==1]
print('var raw-ish',A.ret.mean(),len(A),' wave1 all',B.ret.mean(),len(B))
m=A.merge(B,on=['entry','vol'],suffixes=('_a','_b'))
print(len(m), (m.ret_a-m.ret_b).abs().gt(1e-9).sum()); print(m[(m.ret_a-m.ret_b).abs()>1e-9].head())
