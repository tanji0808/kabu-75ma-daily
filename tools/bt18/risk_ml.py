import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
X=pd.read_pickle('risk_X.pkl')
fe=[c for c in X.columns if c not in ('f20','f10') and X.loc[:'2010',c].notna().mean()>0.9]; print(fe)
y=(X.f20<=-5).astype(int)
P=pd.Series(np.nan,index=X.index)
for yr in range(2011,2027):
    tr=X.index<pd.Timestamp(f'{yr}-01-01')-pd.Timedelta(days=30)   # 答えが分かる分だけ（20営業日余裕）
    te=(X.index.year==yr)
    m=HistGradientBoostingClassifier(max_depth=3,max_iter=150,learning_rate=0.05,min_samples_leaf=80)
    m.fit(X.loc[tr,fe],y[tr]); P[te]=m.predict_proba(X.loc[te,fe])[:,1]
Z=X.assign(p=P).dropna(subset=['p'])
print('2011年以降 全体 大損率',round((Z.f20<=-5).mean()*100,1),'平均',round(Z.f20.mean(),2))
Z['q']=pd.qcut(Z.p.rank(method='first'),5,labels=False)
print(Z.groupby('q').agg(日数=('f20','size'),平均=('f20','mean'),大損率=('f20',lambda s:(s<=-5).mean()*100)).round(2))
from sklearn.metrics import roc_auc_score; print('AUC',round(roc_auc_score((Z.f20<=-5),Z.p),3))
Z.p.to_pickle('risk_p.pkl')
