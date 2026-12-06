import pandas as pd, numpy as np, glob, pickle
J='/home/claude/jqb/derivatives__bars__daily__options__225'
o=pd.concat([pd.read_csv(f,usecols=['Date','Code','Strike','PCDiv','UnderPx','SQD','Settle']) for f in sorted(glob.glob(J+'/*.csv.gz'))])
o=o[o.PCDiv==1]; o['SQD']=pd.to_datetime(o.SQD,errors='coerce'); o['Date']=pd.to_datetime(o.Date)
s,T,y=pickle.load(open('final3_personal.pkl','rb')); T['exit']=pd.to_datetime(T['exit'])
base=T.groupby('exit').net.sum(); base=base[base.index>='2016-09-01']
def dd(x): e=x.sort_index().cumsum(); return (e-e.cummax()).min()/1e4
def run(otm,budget,C=1.95e7,tp=None):
    sqs=sorted(o.SQD.dropna().unique()); out=[]
    for i in range(len(sqs)-1):
        s0,s1=pd.Timestamp(sqs[i]),pd.Timestamp(sqs[i+1])
        day=o[(o.Date>s0)&(o.SQD==s1)]
        if day.empty: continue
        d0=day.Date.min(); x=day[day.Date==d0]; u=x.UnderPx.iloc[0]
        k=x.iloc[(x.Strike-u*(1-otm)).abs().argsort()[:1]]; code=k.Code.iloc[0]; px=float(k.Settle.iloc[0])
        if not px>0: continue
        n=C*budget/(px*1000)
        ser=o[(o.Code==code)&(o.Date>=d0)].sort_values('Date').set_index('Date').Settle
        ser=ser[ser.index<s1]
        fin=max(float(k.Strike.iloc[0])-o[(o.Date<=s1)&(o.SQD==s1)].sort_values('Date').UnderPx.dropna().iloc[-1],0)
        ser=pd.concat([ser,pd.Series([fin],[s1])])
        if tp:  # 値が買値のtp倍になったら売る
            hit=ser[ser>=px*tp]
            if len(hit): ser=ser[:hit.index[0]]
        v=ser*n*1000; dly=v.diff(); dly.iloc[0]=v.iloc[0]-px*n*1000
        out.append(dly)
    return pd.concat(out).groupby(level=0).sum()
print('本体',round(base.sum()/1e4),round(dd(base)))
for otm in (0.05,0.10):
  for b in (0.002,0.004):
    for tp in (None,5,10):
        p=run(otm,b,tp=tp); c=pd.concat([base,p]).groupby(level=0).sum()
        print(f'OTM{otm:.0%} 月{b:.1%} 利確{tp}倍  プット単独{round(p.sum()/1e4)} 合計{round(c.sum()/1e4)} 落込{round(dd(c))}')
