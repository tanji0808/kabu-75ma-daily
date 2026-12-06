import pandas as pd, pickle
B=pd.read_pickle('/home/claude/jqp/bars_long.pkl')
B=B[B.Code.str[4]=='0']; B['c4']=B.Code.str[:4]
B['Date']=pd.to_datetime(B.Date)
out={}; extra={}
for c,g in B.groupby('c4',sort=False):
    if g.Code.nunique()>1: g=g[g.Code==g.Code.value_counts().idxmax()]
    g=g.set_index('Date').sort_index()
    df=pd.DataFrame({'Open':g.O,'High':g.H,'Low':g.L,'Close':g.C,'Volume':g.Vo}).astype('float64').dropna(subset=['Close'])
    df=df[df.Close>0]
    if len(df): out[c]=df; extra[c]=g[['Va','MC','AO','MktCap']]
pickle.dump(out,open('/home/claude/jqp/prices.pkl','wb'),protocol=5)
pickle.dump(extra,open('/home/claude/jqp/extra.pkl','wb'),protocol=5)
print(len(out))
