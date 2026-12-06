import pickle,pandas as pd,numpy as np
PX=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
M=pd.read_csv('/home/claude/k18/data/jq/margin_interest.csv.gz',usecols=['Date','PubDate','Code','ShrtVol','LongVol'])
M['Code']=M.Code.astype(str).str[:4]; M['Date']=pd.to_datetime(M.Date)
M['use']=pd.to_datetime(M.PubDate).fillna(M.Date+pd.Timedelta(days=4))+pd.Timedelta(days=1)
M['ratio']=M.LongVol/M.ShrtVol.replace(0,np.nan)
def sim(df,i,tp=0.08,sl=0.05,hold=10):
    if i+1>=len(df): return None
    o=df.Open.iloc[i+1]
    if not o>0: return None
    for k in range(i+1,min(i+1+hold,len(df))):
        if df.Low.iloc[k]<=o*(1-sl): return (df.index[i+1],-sl-0.002)
        if df.High.iloc[k]>=o*(1+tp): return (df.index[i+1],tp-0.002)
    k=min(i+hold,len(df)-1); return (df.index[i+1],df.Close.iloc[k]/o-1-0.002)
rows=[]
for code,g in M.groupby('Code'):
    df=PX.get(code)
    if df is None or len(df)<60: continue
    df=df[['Open','High','Low','Close','Volume']].dropna(); df=df[df.index>='2012-03-01']
    if len(df)<60: continue
    r=g.sort_values('use').drop_duplicates('use',keep='last').set_index('use').ratio
    rr=r.reindex(df.index.union(r.index)).ffill().reindex(df.index)
    c=df.Close; m25=c.rolling(25).mean(); below=(c<m25)
    b5=below.shift(1).rolling(5).sum()==5
    v=df.Volume; tv=(c*v).rolling(20).mean()
    cond=b5&(c>m25)&(v>=1.5*v.rolling(20).mean().shift(1))&(tv>=1e8)&(rr<0.8)
    last=-99
    for i in np.where(cond.fillna(False).values)[0]:
        if i-last<10: continue
        x=sim(df,i)
        if x: rows.append((code,)+x); last=i
T=pd.DataFrame(rows,columns=['code','entry','ret'])
y=T.groupby(T.entry.dt.year).ret.agg(['count','mean']); print(y.round(4))
print('件',len(T),'平均',round(T.ret.mean()*100,2),'% 勝率',round((T.ret>0).mean()*100))
T.to_pickle('sq5.pkl')
