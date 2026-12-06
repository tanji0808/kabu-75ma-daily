import pandas as pd,numpy as np
C=1.5e7; d=pd.read_pickle('book_mtm.pkl'); us=pd.read_pickle('us.pkl'); IX=pd.read_pickle('IX.pkl')
R=IX.pct_change(fill_method=None).reindex(d.index)
def stats(nm,x,a0='2016-07-19'):
    x=x[x.index>=a0]; eq=x.cumsum(); a=(eq-eq.cummax()).min()
    w=np.array([(lambda e:(e-e.cummax()).min())(x[x.index.year==y].cumsum()) for y in range(2017,2027)])/C*100
    P=lambda p,q:round(x[(x.index>=p)&(x.index<q)].sum()/1e4)
    print(f'{nm:28s} 計{x.sum()/1e4:6.0f} 落込{a/1e4:5.0f}({a/C*100:5.1f}%) 年内最悪{w.min():5.1f}% 15%超{(w<-15).sum()}年 10%超{(w<-10).sum()}年 17-19:{P("2017","2020")} 20-22:{P("2020","2023")} 23-26:{P("2023","2027")}', [round(v) for v in w])
print('2017〜2026（グロース先物がある期間）')
stats('休む（今）',d)
for h in (0.3,0.5,0.7,1.0):
    stats(f'グロース250 持ち高の{h:.0%}売り',d-(h*us.shift(1)*R['0070']).fillna(0))
for h in (0.5,1.0):
    stats(f'TOPIX 持ち高の{h:.0%}売り',d-(h*us.shift(1)*R['0000']).fillna(0))
