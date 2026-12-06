import pandas as pd, numpy as np, glob, pickle, gc
fs=sorted(glob.glob('/home/claude/jqb/equities__bars__daily__premium/*.csv.gz'))
use=['Date','Code','O','H','L','C','Vo','Va','AdjFactor','MC','AO','MktCap']
parts=[]
for f in fs:
    d=pd.read_csv(f,usecols=lambda c:c in use,dtype={'Code':str})
    for c in d.columns:
        if c not in('Date','Code'): d[c]=pd.to_numeric(d[c],errors='coerce').astype('float32')
    parts.append(d)
B=pd.concat(parts,ignore_index=True); del parts; gc.collect()
B=B.drop_duplicates(['Code','Date'],keep='last').sort_values(['Code','Date']).reset_index(drop=True)
print(B.shape, B.Date.min(), B.Date.max(), B.Code.nunique())
# 調整係数：その日より後の AdjFactor の積を掛ける（分割の前の値を今の単位にそろえる）
af=B.AdjFactor.fillna(1.0).astype('float64')
lg=np.log(af)
rev=lg.groupby(B.Code).transform(lambda s:s[::-1].cumsum()[::-1].shift(-1).fillna(0))   # 後ろの日の積
m=np.exp(rev)
for c in ['O','H','L','C','MC','AO']: B[c]=(B[c]*m).astype('float32')
B['Vo']=(B['Vo']/m).astype('float32')
B.to_pickle('/home/claude/jqp/bars_long.pkl')
print('saved')
