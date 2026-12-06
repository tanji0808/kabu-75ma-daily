import pickle,pandas as pd,numpy as np
PX=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
TPX=pd.read_csv('/home/claude/k18/data/jq/topix.csv.gz',index_col='Date',parse_dates=True).C
D=TPX.index[TPX.index>='2007-10-01']
codes=[k for k,v in PX.items() if k[:4].isdigit() and len(v)>100]
C=pd.DataFrame({k:PX[k].Close for k in codes}).reindex(D)
V=pd.DataFrame({k:PX[k].Close*PX[k].Volume for k in codes}).reindex(D)
R=C.pct_change(fill_method=None); rm=TPX.reindex(D).pct_change()
w=60; Er=R.rolling(w,min_periods=40).mean(); Em=rm.rolling(w,min_periods=40).mean()
cov=(R.mul(rm,axis=0)).rolling(w,min_periods=40).mean()-Er.mul(Em,axis=0); beta=cov.div(rm.rolling(w,min_periods=40).var(),axis=0)
tv=V.rolling(20).mean(); weak=C<C.rolling(25).mean()
mon=pd.Series(D.month,index=D); first=mon.ne(mon.shift())
ret=pd.Series(0.0,index=D); hold=[]
for i,d in enumerate(D):
    if i==0: continue
    if first.iloc[i]:
        p=D[i-1]; b=beta.loc[p].where((tv.loc[p]>=3e8)&weak.loc[p]); hold=b.dropna().nlargest(30).index.tolist()
    if hold: ret.iloc[i]=R.loc[d,hold].fillna(0).mean()
ret.to_pickle('basket_hb.pkl')
y=ret.groupby(ret.index.year).apply(lambda s:(1+s).prod()-1); ty=rm.groupby(rm.index.year).apply(lambda s:(1+s).prod()-1)
print(pd.DataFrame({'高ベータ弱含み30':y,'TOPIX':ty}).round(3).to_string())
print('TOPIXとの相関',round(ret.corr(rm),2),'ベータ',round(ret.cov(rm)/rm.var(),2))
