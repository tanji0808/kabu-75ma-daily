import pandas as pd,numpy as np
X=pd.read_pickle('risk_X.pkl')
# 過去だけで決める閾値（拡大窓の分位、最低2年）
def pq(s,q):
    return s.expanding(min_periods=500).quantile(q)
cond={
 '新安値が少ない(油断)': X.nl<=pq(X.nl,0.15),
 '新高値が多い(過熱)': X.nh>=pq(X.nh,0.85),
 '信用の評価損益が良い': X.mpl>=pq(X.mpl,0.85),
 '円安が急': X.usdjpy20>=pq(X.usdjpy20,0.85),
 '米金利上昇が急': X.us10y20>=pq(X.us10y20,0.85),
 'S&P200日線から大きく上': X.spxdev>=pq(X.spxdev,0.85),
 'TOPIX25日線から下': X.dev25<=pq(X.dev25,0.15),
 'S&P5日下落': X.spx5<=pq(X.spx5,0.15),
 'SOX20日下落': X.sox20<=pq(X.sox20,0.15),
 'VIX急上昇': X.vix5>=pq(X.vix5,0.85),
 'ばらつき大': X.disp>=pq(X.disp,0.85),
}
C=pd.DataFrame({k:v.fillna(False) for k,v in cond.items()})
base=(X.f20<=-5).mean()*100
for k in C:
    s=X[C[k]]; print(f'{k:20s} 日数{len(s):5d} 20日先平均{s.f20.mean():5.2f}% 大損率{(s.f20<=-5).mean()*100:5.1f}% (全体{base:.1f}%)')
grp={'過熱':['新安値が少ない(油断)','新高値が多い(過熱)','信用の評価損益が良い','円安が急','米金利上昇が急','S&P200日線から大きく上'],
     '崩れ始め':['TOPIX25日線から下','S&P5日下落','SOX20日下落','VIX急上昇','ばらつき大']}
for g,ks in grp.items():
    sc=C[ks].sum(1)
    for k in range(0,5):
        s=X[sc>=k]; print(g,'該当数≥',k,'日数',len(s),'平均',round(s.f20.mean(),2),'大損率',round((s.f20<=-5).mean()*100,1))
sc=C.sum(1)
for k in range(0,6):
    s=X[sc>=k]; print('合計≥',k,'日数',len(s),'平均',round(s.f20.mean(),2),'大損率',round((s.f20<=-5).mean()*100,1))
C.to_pickle('risk_C.pkl')
