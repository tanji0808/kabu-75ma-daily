exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
t=pd.read_pickle('t_yasumu.pkl'); d=mtm(t,1.5e7); d.to_pickle('book_mtm.pkl')
F=pd.read_pickle('risk_feat.pkl').shift(1)  # 前日までの情報
f20=d[::-1].rolling(20,min_periods=20).sum()[::-1]/1.5e7*100  # 今日から20日の損益%
f10=d[::-1].rolling(10,min_periods=10).sum()[::-1]/1.5e7*100
X=F.join(f20.rename('f20')).join(f10.rename('f10'))
X=X[X.index>='2008-06-01']
print('全体 20日先平均',round(X.f20.mean(),2),'%  20日で-5%以下の確率',round((X.f20<=-5).mean()*100,1),'%')
rows=[]
for c in F.columns:
    x=X[[c,'f20']].dropna()
    if len(x)<800: continue
    q=pd.qcut(x[c].rank(method='first'),10,labels=False)
    g=x.groupby(q).f20.agg(['mean',lambda s:(s<=-5).mean()*100])
    g.columns=['m','p']
    lo,hi=g.iloc[0],g.iloc[-1]
    rows.append(dict(f=c,n=len(x),下位10_平均=round(lo.m,2),下位10_大損率=round(lo.p,1),上位10_平均=round(hi.m,2),上位10_大損率=round(hi.p,1)))
R=pd.DataFrame(rows); R['最悪側大損率']=R[['下位10_大損率','上位10_大損率']].max(1)
pd.set_option('display.width',200); print(R.sort_values('最悪側大損率',ascending=False).to_string(index=False))
X.to_pickle('risk_X.pkl')
