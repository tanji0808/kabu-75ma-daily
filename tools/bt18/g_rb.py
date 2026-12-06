import pandas as pd,numpy as np
C=1.5e7; d=pd.read_pickle('book_mtm.pkl'); us=pd.read_pickle('us.pkl'); IX=pd.read_pickle('IX.pkl')
g=IX['0070'].dropna(); r=g.pct_change().reindex(d.index).fillna(0)
dev25=(g/g.rolling(25).mean()-1).reindex(d.index).ffill().shift(1)
r10=g.pct_change(10).reindex(d.index).ffill().shift(1)
base_h=(0.5*us.shift(1)).fillna(0)
def st(nm,x,a0):
    x=x[x.index>=a0]; eq=x.cumsum(); a=(eq-eq.cummax()).min(); ys=sorted(set(x.index.year))
    w=np.array([(lambda q:(q-q.cummax()).min())(x[x.index.year==y].cumsum()) for y in ys])/C*100
    return f'計{x.sum()/1e4:6.0f} 落込{a/C*100:5.1f}% 年内最悪{w.min():5.1f}% 15%超{(w<-15).sum()}'
def mk(sig,N,act):
    on=pd.Series(0,index=d.index); idx=np.where(sig.fillna(False).values)[0]
    for i in idx: on.iloc[i:i+N]=1
    pos=-base_h.copy()                     # 普段は売り
    if act=='cover': pos[on==1]=0
    else: pos[on==1]=act*C                  # 買い（資金のact割合）
    hp=pos*r - pos.abs()*0.0115/250*(pos<0)
    return hp,on
print('              ', '2008〜（指数で代用）                 |  2018〜')
hp0=-base_h*r-base_h*0.0115/250
print(f'{"いつも半分売り":28s}', st('',d+hp0,'2008-06-01'),'|',st('',d+hp0,'2018-02-02'))
for nm,sig in [('25日線-10%',dev25<=-0.10),('25日線-15%',dev25<=-0.15),('10日で-12%',r10<=-0.12),('10日で-18%',r10<=-0.18)]:
    for N in (5,10,20):
        for act in ('cover',0.2,0.4):
            hp,on=mk(sig,N,act)
            add=(hp-hp0)
            print(f'{nm} {N}日 {"買戻すだけ" if act=="cover" else f"資金{act:.0%}買い":8s} 日数{int(on.sum()):4d}', st('',d+hp,'2008-06-01'),'|',st('',d+hp,'2018-02-02'), f'差{add.sum()/1e4:+.0f}')
print('---期間別の上乗せ')
for nm,sig,N,act in [('25日線-15% 20日 買戻すだけ',dev25<=-0.15,20,'cover'),('25日線-15% 10日 20%買い',dev25<=-0.15,10,0.2),('25日線-15% 20日 20%買い',dev25<=-0.15,20,0.2),('25日線-12% 20日 20%買い',dev25<=-0.12,20,0.2),('25日線-18% 20日 20%買い',dev25<=-0.18,20,0.2)]:
    hp,on=mk(sig,N,act); add=hp-hp0
    P=lambda a,b:round(add[(add.index>=a)&(add.index<b)].sum()/1e4)
    st_=on.diff().fillna(on.iloc[0])==1; eps=on.index[st_.values]
    print(nm,'回数',len(eps),'08-13',P('2008','2014'),'14-19',P('2014','2020'),'20-26',P('2020','2027'),'年別',{y:round(v/1e4) for y,v in add.groupby(add.index.year).sum().items() if abs(v)>5e4})
    if '15% 20日 20%' in nm: print('  発動日', [str(x.date()) for x in eps])
