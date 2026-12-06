import pickle,pandas as pd,numpy as np
s,T,y=pickle.load(open('final3_personal.pkl','rb'))
T['exit']=pd.to_datetime(T['exit']); d=T.groupby('exit').net.sum()
P=pd.read_pickle('puts.pkl')
def dd(x): e=x.sort_index().cumsum(); return (e-e.cummax()).min()/1e4
base=d[d.index>='2016-09-01']
print('2016-09以降 本体 計',round(base.sum()/1e4),'落込',round(dd(base)))
e=base.sort_index().cumsum(); m=(e-e.cummax()); print('本体の最大落込の底',m.idxmin())
for k in (1,2,3,5):
    p=P.set_index('sq').pnl*k/3*1  # puts.pklは予算0.3%
    p.index=pd.to_datetime(p.index)
    c=pd.concat([base,p]).groupby(level=0).sum()
    print(f'プット 月{0.1*k:.1%}予算 計',round(c.sum()/1e4),'落込',round(dd(c)))
# 本体の年別とプット年別
yb=base.groupby(base.index.year).sum()/1e4; yp=P.groupby(P.sq.dt.year).pnl.sum()/1e4
print(pd.DataFrame({'本体':yb.round(),'プット0.3%':yp.round()}))
