"""市場全体の特徴（日ごと）。日付はその日の引けの時点で分かっている値（週次・日次の公表日に合わせる）。"""
import pandas as pd, numpy as np, glob, pickle
J='/home/claude/jqb'
def cat(g,usecols=None):
    return pd.concat([pd.read_csv(f,usecols=usecols,dtype={'Code':str}) for f in sorted(glob.glob(f'{J}/{g}/*.csv.gz'))],ignore_index=True)
M={}
# 日経225オプション：プット・コールの出来高比、ATM付近のIV（期近）
o=cat('derivatives__bars__daily__options__225',['Date','Vo','Strike','PCDiv','CM','IV','UnderPx','LTD'])
o=o[o.Vo>0]
pc=o.pivot_table(index='Date',columns='PCDiv',values='Vo',aggfunc='sum')
print('PCDiv', pc.columns.tolist())
M['pcr']=pc.iloc[:,0]/pc.iloc[:,1]
o['near']=(o.Strike/o.UnderPx-1).abs()<=0.03
o['dte']=(pd.to_datetime(o.LTD,errors='coerce')-pd.to_datetime(o.Date)).dt.days
fm=o[o.near&(o.dte>=7)].copy()
fm=fm[fm.dte==fm.groupby('Date').dte.transform('min')]
M['iv']=fm.groupby('Date').apply(lambda g:np.average(g.IV,weights=g.Vo) if g.Vo.sum()>0 else np.nan)
# 先物：日経225（ラージ）期近の建玉と、日経平均との乖離
f=cat('derivatives__bars__daily__futures',['Code','ProdCat','Date','Settle','OI','Vo','CM','SQD'])
print(f.ProdCat.value_counts().head(8).to_dict())
nk=f[f.ProdCat.isin(['NK225F'])].copy()
nk=nk[nk.OI>0]; nk['SQD']=pd.to_datetime(nk.SQD,errors='coerce')
nk=nk[nk.SQD>=pd.to_datetime(nk.Date)]
front=nk.sort_values('SQD').groupby('Date').first()
M['nk_oi']=nk.groupby('Date').OI.sum(); M['nk_settle']=front.Settle
# 投資部門別（週次・公表日で）
it=pd.read_csv('/home/claude/k18/data/jq/investor_types.csv.gz'); it=it[it.Section=='TokyoNagoya'].sort_values('EnDate')
for c in ('FrgnBal','IndBal','InvTrBal','BusCoBal','TrstBnkBal' if 'TrstBnkBal' in it else 'BankBal','SecCoBal'):
    if c in it: M[c+'4']=pd.Series((pd.to_numeric(it[c],errors='coerce').rolling(4).sum()/1e8).values,index=it.PubDate.values)
# 市場全体の空売り比率（日次・業種合計）
s=pd.read_csv('/home/claude/k18/data/jq/short_ratio.csv.gz')
g=s.groupby('Date')[['SellExShortVa','ShrtWithResVa','ShrtNoResVa']].sum()
M['short_ratio']=(g.ShrtWithResVa+g.ShrtNoResVa)/g.sum(axis=1)*100
# 日々公表・注意の件数（日次）
a=pd.read_csv('/home/claude/k18/data/jq/margin_alert.csv.gz',usecols=['PubDate','Code'])
M['alert_n']=a.groupby('PubDate').size()
# 市場全体の信用倍率・買い残の変化（週次 2012〜、公表は翌週）
mi=pd.read_csv('/home/claude/k18/data/jq/margin_interest.csv.gz',usecols=['Date','LongVol','ShrtVol'])
mm=mi.groupby('Date')[['LongVol','ShrtVol']].sum(); mm.index=(pd.to_datetime(mm.index)+pd.Timedelta(days=5)).strftime('%Y-%m-%d')
M['mkt_mratio']=mm.LongVol/mm.ShrtVol; M['mkt_long4']=mm.LongVol.pct_change(4)
MK=pd.DataFrame({k:(lambda s:s[~s.index.duplicated(keep='last')])(pd.Series(v)) for k,v in M.items()})
MK.index=pd.to_datetime(MK.index); MK=MK.sort_index()
pickle.dump(MK,open('/home/claude/bt18/mkt.pkl','wb')); print(MK.apply(lambda s:s.first_valid_index()).to_string()); print(MK.describe().T.round(2).to_string())
