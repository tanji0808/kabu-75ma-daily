import pandas as pd,numpy as np,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
U=set(pd.read_csv('universe.csv',dtype=str).iloc[:,0])
sigs=[];trades=[]
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean(); return 100-100/(1+u/v)
for code in U:
    df=P.get(code)
    if df is None or len(df)<120: continue
    df=df.loc[:'2010-06-30']
    c=df.Close; o=df.Open; v=df.Volume
    if len(c)<120: continue
    m75=c.rolling(75).mean(); m25=c.rolling(25).mean(); sd=c.rolling(25).std(ddof=0); d1=m25-sd; u1=m25+sd
    r=rsi(c); up5=c/c.shift(5)-1; vol20=v.rolling(20).mean()
    brk=(c>m75)&(c.shift(1)<=m75.shift(1))&(up5<=0.03)&(r<=60)&(vol20>=5e5)
    idx=np.where(brk.values)[0]
    C=c.values;O=o.values;D1=d1.values;U1=u1.values;H=df.High.values;L=df.Low.values;V=v.values;dates=df.index
    busy=-1
    for t in idx:
        if dates[t]<pd.Timestamp('2008-08-25') or dates[t]>pd.Timestamp('2009-12-31') or t<=busy or t+1>=len(C): continue
        e=t+1; buy=O[e]; width=buy-D1[t] if D1[t]<buy else buy*0.03
        lock=stop=None; ex=None; why=None
        for j in range(e,min(len(C),e+120)):
            if stop is None:
                if C[j]<D1[j]: ex,why=j,'−1σ割れ'; line=D1[j]; break
                if C[j]>=buy+width: lock=stop=buy+width
            else:
                if C[j]<stop: ex,why=j,('利益確保割れ' if stop==lock else '+1σ引き上げ割れ'); line=stop; break
                if C[j]>U1[j]: stop=max(stop,U1[j])
        if ex is None:
            ex=min(len(C),e+120)-1; why='期間満了'; line=np.nan
            sell_i=ex  # 引けで
            px=C[ex]; note=''
        else:
            sell_i=ex+1
            if sell_i>=len(C): continue
            # 値段がつかない：出来高0、またはストップ安張り付き（4本値同じで前日比−10%以下）
            k=sell_i; note=''
            while k<len(C) and (V[k]==0 or (O[k]==H[k]==L[k]==C[k] and C[k]/C[k-1]-1<=-0.10)):
                k+=1
            if k>sell_i: note=f'値段つかず{k-sell_i}日'
            if k>=len(C): continue
            sell_i=k; px=O[k]
        gap=(px/line-1) if line==line else np.nan
        trades.append(dict(code=code,sig=dates[t],entry=dates[e],exit=dates[sell_i],buy=buy,sell=px,ret=px/buy-1-0.002,why=why,note=note,gap=gap,vol=V[t]))
        busy=sell_i
T=pd.DataFrame(trades).sort_values(['entry','vol'],ascending=[True,False]).reset_index(drop=True)
# 1,000万円・同時10銘柄・1銘柄100万円
open_=[];res=[]
for r in T.itertuples():
    open_=[q for q in open_ if q>r.entry]
    if len(open_)>=10: continue
    open_.append(r.exit); res.append(r)
R=pd.DataFrame(res); R['pnl']=1e6*R.ret
R.to_pickle('ma75_lehman.pkl'); print(len(T),len(R))
