exec(open('/home/claude/bt18/regime.py').read().split("runc('土台（今のルール）'")[0])
etf=P['1306'].Close if 'P' in globals() else None
import pickle as _p
PP=_p.load(open('/home/claude/jqp/prices.pkl','rb')); etf=PP['1306'].Close.reindex(DAYS).ffill()
r1=etf.pct_change().fillna(0)
REG['弱気D（50日線が200日線の下）']=(TPX.rolling(50).mean()<ma).astype(float)
def daily_base(S_):
    r,t,y=sim(S_,1.5e7,PUSE,UN,lev=1.3,cap_per=3e6,short=SH0)
    us=np.zeros(len(DAYS)); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=pd.Series(-np.maximum(us-1.5e7,0)*0.028/250,index=DAYS)
    d=t.groupby('exit').net.sum(); d.index=pd.to_datetime(d.index); d=d.reindex(DAYS,fill_value=0)+it
    return d,t
S_={}
for k,v in A.items():
    b=base(k,v); S_[k]=v.assign(mult=np.where(v.vix>=20,2.0,1.0) if k=='RB' else (np.where(v.t60<=-0.25,0.0,1.0) if k=='GD' else 1.0),capx=b.get('capx',1.0))
D0,T0=daily_base(S_)
def summ(name,d):
    eq=d.cumsum(); y=d.groupby(d.index.year).sum()
    P3=lambda a,b:round(d[(d.index>=a)&(d.index<b)].sum()/1e4)
    print(f'{name:44s}',dict(計=round(d.sum()/1e4),落込=round((eq-eq.cummax()).min()/1e4),期1=P3('2008','2014'),期2=P3('2014','2020'),期3=P3('2020','2027'),負け年=int((y<0).sum()),最悪年=round(y.min()/1e4),
          y08_12=[int(round(v/1e4)) for v in y.loc[2008:2012].values]),flush=True)
summ('今のルール',D0)
for nm,reg in REG.items():
    bear=reg.reindex(DAYS).ffill().shift(1).fillna(0)          # 前の日の引けで判定して次の日から持つ
    for h in (0.2,0.3,0.5):
        hp=-h*1.5e7*bear*r1 - h*1.5e7*bear*0.025/250            # TOPIXを売る（配当・手数料などで年2.5%の不利）
        summ(f'{nm[:3]} TOPIX売り {int(h*100)}%',D0+hp)
