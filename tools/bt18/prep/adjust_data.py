"""決算の1株あたりの値・株数と、信用残の株数を、今の株数の単位（株価と同じ分割調整）にそろえる。"""
import pandas as pd, numpy as np
B=pd.read_pickle('/home/claude/jqp/bars_long.pkl')[['Date','Code','AdjFactor']]
B=B[B.Code.str[4]=='0'].copy(); B['code']=B.Code.str[:4]
lg=np.log(B.AdjFactor.fillna(1.0).astype('float64'))
B['m']=np.exp(lg.groupby(B.Code).transform(lambda s:s[::-1].cumsum()[::-1].shift(-1).fillna(0)))
B['Date']=pd.to_datetime(B.Date)
B=B.sort_values('Date')[['Date','code','m']]
def attach(df,dcol):
    df=df.copy(); df['_d']=pd.to_datetime(df[dcol].str[:10],errors='coerce'); df['code']=df.Code.str[:4]
    ok=df._d.notna(); a=df[ok].sort_values('_d')
    a=pd.merge_asof(a,B.rename(columns={'Date':'_d'}),on='_d',by='code',direction='backward')
    # 上場前など前の日がない時は、後ろの最初の日の値
    miss=a.m.isna()
    if miss.any():
        b=pd.merge_asof(a[miss].drop(columns='m'),B.rename(columns={'Date':'_d'}),on='_d',by='code',direction='forward')
        a.loc[miss,'m']=b.m.values
    a['m']=a.m.fillna(1.0)
    return a
O='/home/claude/k18/data/jq/'
f=pd.read_csv(O+'fins_summary.csv.gz',dtype=str); f=attach(f,'DiscDate')
for c in ['EPS','BPS','FEPS','NxFEPS','DivAnn','FDivAnn','NxFDivAnn']:
    if c in f: f[c]=(pd.to_numeric(f[c],errors='coerce')*f.m).astype(object)
for c in ['ShOutFY','TrShFY']:
    if c in f: f[c]=(pd.to_numeric(f[c],errors='coerce')/f.m).astype(object)
print('fins 調整あり', (f.m!=1).sum(), '/', len(f))
f.drop(columns=['_d','code','m']).to_csv(O+'fins_summary.csv.gz',index=False,compression='gzip')
g=pd.read_csv(O+'margin_interest.csv.gz',dtype=str); g=attach(g,'Date')
for c in ['ShrtVol','LongVol','ShrtStdVol','LongStdVol','ShrtNegVol','LongNegVol']:
    if c in g: g[c]=(pd.to_numeric(g[c],errors='coerce')/g.m).astype(object)
print('margin 調整あり', (g.m!=1).sum(), '/', len(g))
g.drop(columns=['_d','code','m']).to_csv(O+'margin_interest.csv.gz',index=False,compression='gzip')
