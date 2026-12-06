import pickle,pandas as pd,numpy as np
PX=pickle.load(open('/home/claude/jqp/prices.pkl','rb')); IA=pd.read_pickle('ir_all.pkl'); IX=pd.read_pickle('IX.pkl')
tp=IX['0000'].dropna(); t20=tp.pct_change(20)
def sim(df,i,tp_=0.06,sl=0.06,hold=4):
    if i+1>=len(df): return None
    o=df.Open.iloc[i+1]
    if not o>0: return None
    for k in range(i+1,min(i+1+hold,len(df))):
        lo,hi=df.Low.iloc[k],df.High.iloc[k]
        if lo<=o*(1-sl): return (df.index[i+1],df.index[k],-sl-0.002)
        if hi>=o*(1+tp_): return (df.index[i+1],df.index[k],tp_-0.002)
    k=min(i+hold,len(df)-1); return (df.index[i+1],df.index[k],df.Close.iloc[k]/o-1-0.002)
def scan(df,mask,events=None):
    out=[]
    c=df.Close; h10=df.High.rolling(10).max(); m25=c.rolling(25).mean(); tv=(c*df.Volume).rolling(20).mean()
    rng=(df.High-df.Low).replace(0,np.nan); pos=(c-df.Low)/rng
    cond=(c/h10-1<=-0.07)&(c/h10-1>=-0.13)&(c/m25-1<=-0.05)&(c/m25-1>=-0.12)&(c<c.shift())&(pos<0.3)&(tv>=1e8)
    tt=t20.reindex(df.index).ffill(); cond&=(tt>-0.08)
    cond&=mask
    last=-99
    for i in np.where(cond.values)[0]:
        if i-last<5: continue
        r=sim(df,i)
        if r: out.append(r); last=i
    return out
rows=[]
for code,g in IA.groupby('code'):
    df=PX.get(code)
    if df is None or len(df)<60: continue
    df=df[['Open','High','Low','Close','Volume']].dropna()
    m=pd.Series(False,index=df.index)
    for s in g.signal:
        i=df.index.searchsorted(pd.Timestamp(s)); m.iloc[i+1:i+41]=True
    for e,x,r in scan(df,m): rows.append((code,e,x,r))
T=pd.DataFrame(rows,columns=['code','entry','exit','ret'])
def rep(T,nm):
    y=T.groupby(T.entry.dt.year).ret.agg(['count','mean'])
    P=lambda a,b:T[(T.entry>=a)&(T.entry<b)].ret
    print(nm,'件',len(T),'平均',round(T.ret.mean()*100,2),'%','勝率',round((T.ret>0).mean()*100),'%',
      '期',[f'{len(P(a,b))}件 {P(a,b).mean()*100:+.2f}%' for a,b in (('2008','2014'),('2014','2020'),('2020','2027'))])
    print('  2010',y.loc[2010].round(3).tolist() if 2010 in y.index else '-','2012',y.loc[2012].round(3).tolist() if 2012 in y.index else '-')
rep(T,'④上方修正後の押し目')
T.to_pickle('pb4.pkl')
# 業績条件なし（全銘柄・価格だけ）の参考
rows=[]
for code,df in PX.items():
    if len(df)<60 or not code[:4].isdigit(): continue
    df=df[['Open','High','Low','Close','Volume']].dropna()
    df=df[df.index>='2008-05-01']
    if len(df)<60: continue
    for e,x,r in scan(df,pd.Series(True,index=df.index)): rows.append((code,e,x,r))
T2=pd.DataFrame(rows,columns=['code','entry','exit','ret']); rep(T2,'参考：業績条件なし')
T2.to_pickle('pb4_all.pkl')
