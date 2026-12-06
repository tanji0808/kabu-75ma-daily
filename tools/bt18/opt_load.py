import pandas as pd,glob,numpy as np
fs=sorted(glob.glob('/home/claude/jqb/derivatives__bars__daily__options__225/*.csv.gz'))
L=[]
for f in fs:
    d=pd.read_csv(f,usecols=['Date','PCDiv','CM','Strike','C','Settle','SQD','EmMrgnTrgDiv'])
    d=d[d.PCDiv==1]
    if 'EmMrgnTrgDiv' in d: d=d[d.EmMrgnTrgDiv!=1] if (d.EmMrgnTrgDiv==1).any() and (d.EmMrgnTrgDiv==2).any() else d
    d['px']=d.Settle.where(d.Settle.notna(),d.C.where(d.C>0))
    L.append(d[['Date','CM','Strike','px','SQD']])
P=pd.concat(L); P['Date']=pd.to_datetime(P.Date)
# 週次などを除く：CMが YYYY-MM 形式の月限のみ
P=P[P.CM.astype(str).str.match(r'^\d{4}-\d{2}$')]
P=P.drop_duplicates(['Date','CM','Strike'],keep='last')
P.to_pickle('n225put.pkl'); print(len(P),P.Date.min(),P.Date.max(), P.px.notna().mean())
