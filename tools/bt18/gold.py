import pandas as pd,pickle
P=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
s,T,y=pickle.load(open('final3_personal.pkl','rb')); T['exit']=pd.to_datetime(T['exit'])
base=T.groupby('exit').net.sum()
def dd(x): e=x.sort_index().cumsum(); return (e-e.cummax()).min()/1e4
def per(x): return [round(x[(x.index>=a)&(x.index<b)].sum()/1e4) for a,b in (('2008','2014'),('2014','2020'),('2020','2027'))]
print('本体',round(base.sum()/1e4),round(dd(base)),per(base))
for c in ('1540','1328','2510','1346','1571'):
    k=[x for x in P if str(x).startswith(c)]
    if not k: print(c,'なし'); continue
    df=P[k[0]]; cl=df['C'] if 'C' in df else df.iloc[:,3]
    r=cl.pct_change().dropna(); r.index=pd.to_datetime(r.index); print(c,'開始',r.index.min().date())
    for w in (0.1,0.2,0.3):
        g=r*1.95e7*w; cc=pd.concat([base,g]).groupby(level=0).sum()
        print(f'  {c} 資金の{w:.0%}を常に保有  計{round(cc.sum()/1e4)} 落込{round(dd(cc))} 期間別{per(cc)}')
