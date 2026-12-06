import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
U=set(pd.read_csv('universe.csv',dtype=str).iloc[:,0])
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); return 100-100/(1+u/v)
L=[]
for code in U:
    df=P.get(code)
    if df is None or len(df)<120: continue
    c=df.Close; o=df.Open; v=df.Volume
    m75=c.rolling(75).mean(); m25=c.rolling(25).mean(); sd=c.rolling(25).std(ddof=0); d1=(m25-sd).values; u1=(m25+sd).values
    r=rsi(c); up5=c/c.shift(5)-1; vol20=v.rolling(20).mean()
    s5=(m75/m75.shift(5)-1).values; s20=(m75/m75.shift(20)-1).values
    sig=(c>m75)&(c.shift(1)<=m75.shift(1))&(vol20>=5e5)&(up5<=0.03)&(r<=60)
    C=c.values;O=o.values;dates=df.index;V=v.values
    busy=-1
    for t in np.where(sig.values)[0]:
        if t<=busy or t+1>=len(C): continue
        e=t+1; buy=O[e]; width=buy-d1[t] if d1[t]<buy else buy*0.03; stop=None; ex=None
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
            xi=ex+1
            if xi>=len(C): continue
            px=O[xi]
        L.append((dates[e],dates[xi],px/buy-1-0.002,V[t],s5[t],s20[t])); busy=xi
X=pd.DataFrame(L,columns=['entry','exit','ret','vol','s5','s20']); X.to_pickle('ma75_slope.pkl')
def stats(Y):
    Z=Y[(Y.exit>='2008-09-01')&(Y.exit<'2009-04-01')]
    per=lambda a,b:Y[(Y.entry>=a)&(Y.entry<b)].ret.mean()*100
    return f'{len(Y):6d}回 平均{Y.ret.mean()*100:+.2f}% 勝率{(Y.ret>0).mean()*100:.0f}% リーマン{Z.ret.mean()*100:+.1f}% 期別 {per("2008","2014"):+.2f}/{per("2014","2020"):+.2f}/{per("2020","2027"):+.2f}'
def port(Y):
    Y=Y.sort_values(['entry','vol'],ascending=[True,False]); op=[];rows=[]
    for r in Y.itertuples():
        op=[q for q in op if q>r.entry]
        if len(op)>=10: continue
        op.append(r.exit); rows.append(r)
    R=pd.DataFrame(rows); R['pnl']=1e6*R.ret; d=R.groupby('exit').pnl.sum().sort_index(); eq=d.cumsum(); y=d.groupby(d.index.year).sum()
    return f'1,000万円で回すと 計{R.pnl.sum()/1e4:+,.0f}万 落込{(eq-eq.cummax()).min()/1e4:,.0f}万 負け年{int((y<0).sum())}'
print('全部（今）        ',stats(X),'|',port(X))
for nm,m in [('5日で上向き',X.s5>0),('5日で下向き',X.s5<=0),('20日で上向き',X.s20>0),('20日で下向き',X.s20<=0),('20日で+1%以上',X.s20>0.01),('5日で−0.5%より上',X.s5>-0.005)]:
    print(f'{nm:16s}',stats(X[m]),'|',port(X[m]))
