import pandas as pd,pickle
s,T,y=pickle.load(open('final3_personal.pkl','rb')); T['exit']=pd.to_datetime(T['exit']); T['entry']=pd.to_datetime(T['entry'])
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
tp=P['1306']['Close']
t20=tp.pct_change(20); t60=tp.pct_change(60); dev=tp/tp.rolling(200).mean()-1
mac=pd.read_csv('/home/claude/k18/data/macro.csv.gz',index_col=0,parse_dates=True); print(mac.columns.tolist()[:20])
def dd(x): e=x.sort_index().cumsum(); return (e-e.cummax()).min()/1e4
def per(x): return [round(x[(x.index>=a)&(x.index<b)].sum()/1e4) for a,b in (('2008','2014'),('2014','2020'),('2020','2027'))]
S=T[T.side=='空売り'].copy(); O=T[T.side!='空売り']
f=lambda z: z.shift(1).reindex(S.entry,method='ffill').values
S['t60']=f(t60); S['dev']=f(dev); S['t20']=f(t20)
vc=[c for c in mac.columns if 'VIX' in c.upper()]
if vc: S['vix']=f(mac[vc[0]])
print('空売り 計',round(S.net.sum()/1e4), len(S), per(S.set_index('exit').net))
tests=[('TOPIX60日≤-20%',S.t60<=-0.20),('TOPIX60日≤-15%',S.t60<=-0.15),('200日線-20%以下',S.dev<=-0.20),('200日線-15%以下',S.dev<=-0.15),('200日線-10%以下',S.dev<=-0.10),('20日≤-10%',S.t20<=-0.10)]
if vc: tests+= [(f'VIX≥{v}',S.vix>=v) for v in (30,35,40)]
for nm,mask in tests:
    mask=pd.Series(mask,index=S.index).fillna(False)
    keep=S[~mask]; c=pd.concat([O,keep]).groupby('exit').net.sum()
    print(f'{nm} で空売り休み: 除外{int(mask.sum())}件 その損益{round(S[mask].net.sum()/1e4)} 計{round(c.sum()/1e4)} 落込{round(dd(c))} {per(c)}')
print('---')
for v in (25,27,28,30,32,33):
    mask=pd.Series(S.vix>=v,index=S.index).fillna(False); c=pd.concat([O,S[~mask]]).groupby('exit').net.sum()
    print(f'VIX≥{v}: 除外{int(mask.sum())} 損益{round(S[mask].net.sum()/1e4)} 計{round(c.sum()/1e4)} 落込{round(dd(c))} {per(c)}')
# VIX高いときは空売りを半分
for v in (25,30):
    S2=S.copy(); S2.loc[S2.vix>=v,'net']*=0.5; c=pd.concat([O,S2]).groupby('exit').net.sum()
    print(f'VIX≥{v}は半分: 計{round(c.sum()/1e4)} 落込{round(dd(c))} {per(c)}')
# 2010-07以降の落込
