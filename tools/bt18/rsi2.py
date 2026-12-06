import pickle,pandas as pd,numpy as np
PX=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
def rsi2(c):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=0.5,adjust=False).mean(); l=(-d.clip(upper=0)).ewm(alpha=0.5,adjust=False).mean(); return 100*u/(u+l)
out={'RSI2<10':[],'2日続落−4%':[]}
for code,df in PX.items():
    if not code[:4].isdigit() or len(df)<250: continue
    df=df[['Open','High','Low','Close','Volume']].dropna(); df=df[df.index>='2007-06-01']
    if len(df)<250: continue
    c=df.Close; o=df.Open.values; cv=c.values; m200=c.rolling(200).mean(); m5=c.rolling(5).mean().values
    tv=(c*df.Volume).rolling(20).mean()
    big=(tv>=2e9)&(c>m200)&(df.index>='2008-05-01')
    sigs={'RSI2<10':big&(rsi2(c)<10),'2日続落−4%':big&(c<c.shift())&(c.shift()<c.shift(2))&(c/c.shift(2)-1<=-0.04)}
    for nm,s in sigs.items():
        last=-9
        for i in np.where(s.fillna(False).values)[0]:
            if i<=last or i+1>=len(df): continue
            e=o[i+1]
            if not e>0: continue
            j=i+1
            while j<min(i+6,len(df)-1) and not cv[j]>m5[j]: j+=1
            out[nm].append((code,df.index[i+1],cv[j]/e-1-0.002)); last=j
for nm,v in out.items():
    T=pd.DataFrame(v,columns=['code','entry','ret']); y=T.groupby(T.entry.dt.year).ret.agg(['count','mean'])
    print(nm,'件',len(T),'平均',round(T.ret.mean()*100,2),'% 勝率',round((T.ret>0).mean()*100))
    print(y.assign(mean=(y['mean']*100).round(2)).T.to_string())
    T.to_pickle(f'rsi_{"a" if "RSI" in nm else "b"}.pkl')
