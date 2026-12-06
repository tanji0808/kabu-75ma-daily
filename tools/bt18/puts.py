import pandas as pd, numpy as np, glob, pickle
J='/home/claude/jqb/derivatives__bars__daily__options__225'
o=pd.concat([pd.read_csv(f,usecols=['Date','Code','C','Strike','PCDiv','CM','UnderPx','SQD','Settle','Vo']) for f in sorted(glob.glob(J+'/*.csv.gz'))])
o=o[o.PCDiv==1]  # プット
o['SQD']=pd.to_datetime(o.SQD,errors='coerce'); o['Date']=pd.to_datetime(o.Date)
# 毎月、SQの翌営業日に、次のSQまでの期近プットで、権利行使価格が原資産の(1-otm)に一番近いものを買う。値段はその日の清算値。SQで本質的価値を受け取る
def run(otm=0.10,budget=0.003,C=1.95e7):
    sqs=sorted(o.SQD.dropna().unique()); rows=[]
    for i in range(len(sqs)-1):
        s0,s1=pd.Timestamp(sqs[i]),pd.Timestamp(sqs[i+1])
        day=o[(o.Date>s0)&(o.SQD==s1)]
        if day.empty: continue
        d0=day.Date.min(); x=day[day.Date==d0]
        u=x.UnderPx.iloc[0]; k=x.iloc[(x.Strike-u*(1-otm)).abs().argsort()[:1]]
        px=float(k.Settle.iloc[0]); K=float(k.Strike.iloc[0])
        if not px>0: continue
        fin=o[(o.Date<=s1)&(o.SQD==s1)]; uend=fin.sort_values('Date').UnderPx.dropna().iloc[-1]
        pay=max(K-uend,0); n=C*budget/(px*1000)    # 1枚＝1,000倍
        rows.append(dict(buy=d0,sq=s1,K=K,px=px,u0=u,u1=uend,pnl=n*1000*(pay-px)))
    return pd.DataFrame(rows)
for otm in (0.05,0.10,0.15):
    for b in (0.002,0.005):
        R=run(otm,b); y=R.groupby(R.sq.dt.year).pnl.sum()/1e4
        print(f'OTM{otm:.0%} 予算月{b:.1%}', '合計',round(R.pnl.sum()/1e4),'万','2008',round(y.get(2008,0)),'2011',round(y.get(2011,0)),'2020',round(y.get(2020,0)),'最悪年',round(y.min()))
R=run(0.10,0.003); R.to_pickle('/home/claude/bt18/puts.pkl')
