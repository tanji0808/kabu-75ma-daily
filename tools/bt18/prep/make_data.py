import pandas as pd, glob, os
J='/home/claude/jqb'; O='/home/claude/k18/data/jq'
def cat(g, cols=None, dedup=None):
    fs=sorted(glob.glob(f'{J}/{g}/*.csv.gz'))
    d=pd.concat([pd.read_csv(f,dtype=str) for f in fs],ignore_index=True)
    if cols: d=d[[c for c in cols if c in d.columns]]
    if dedup: d=d.drop_duplicates(dedup,keep='last')
    return d
old=lambda n: pd.read_csv(f'/home/claude/kabu-75ma-daily/data/jq/{n}',dtype=str,nrows=1).columns.tolist()
f=cat('fins__summary',old('fins_summary.csv.gz')); print('fins',len(f),f.DiscDate.min()); f.to_csv(f'{O}/fins_summary.csv.gz',index=False,compression='gzip')
m=cat('markets__margin-interest',old('margin_interest.csv.gz'),['Date','Code']); print('margin',len(m),m.Date.min()); m.to_csv(f'{O}/margin_interest.csv.gz',index=False,compression='gzip')
t=cat('indices__bars__daily__topix',None,['Date']); print('topix',len(t),t.Date.min()); t.to_csv(f'{O}/topix.csv.gz',index=False,compression='gzip')
s=cat('markets__short-sale-report',None); print('ssr',len(s)); s.to_csv(f'{O}/short_sale_report.csv.gz',index=False,compression='gzip')
r=cat('markets__short-ratio',None,['Date','S33']); r.to_csv(f'{O}/short_ratio.csv.gz',index=False,compression='gzip')
a=cat('markets__margin-alert',None); a.to_csv(f'{O}/margin_alert.csv.gz',index=False,compression='gzip')
iv=cat('equities__investor-types',None); print('inv cols same?', old('investor_types.csv.gz')==iv.columns.tolist()); iv.to_csv(f'{O}/investor_types.csv.gz',index=False,compression='gzip')
# 上場銘柄一覧：月ごとに最初の日のスナップショット
fs=sorted(glob.glob(f'{J}/equities__master/*.csv.gz')); parts=[]
for fn in fs:
    d=pd.read_csv(fn,dtype=str); d=d[d.Date==d.Date.min()]; parts.append(d)
h=pd.concat(parts,ignore_index=True); h[old('master_history.csv.gz')].to_csv(f'{O}/master_history.csv.gz',index=False,compression='gzip'); print('master',len(h),h.Date.nunique())
