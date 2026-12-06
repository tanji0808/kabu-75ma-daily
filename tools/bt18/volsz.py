exec(open('/home/claude/bt18/dd10.py').read())
S0,sh=CF['休む']
RV={k:v.Close.pct_change().rolling(20).std() for k,v in PX.items()}
def sv(d):
    out=[]
    for c,s in zip(d.code,d.signal):
        x=RV.get(c); 
        try: out.append(x.asof(pd.Timestamp(s)))
        except Exception: out.append(np.nan)
    return np.array(out)
for k in S0: S0[k]=S0[k].assign(sv=sv(S0[k]))
allv=pd.concat([S0[k].sv for k in S0 if k not in('KR','TM')]); med=allv.median(); print('中央値の日次変動',round(med,4))
tp=PX['1306'].Close; trv=tp.pct_change().rolling(20).std()*np.sqrt(250)
def withm(fn):
    S={}
    for k,v in S0.items():
        base=v['mult'].fillna(1).values if 'mult' in v else np.ones(len(v))
        S[k]=v.assign(mult=base*fn(k,v))
    return S
ev('休む（今）',S0,sh)
for lo,hi in ((0.5,1.5),(0.5,1.0),(0.33,1.0)):
    ev(f'銘柄の値動きで大きさ調整 {lo}-{hi}',withm(lambda k,v:np.ones(len(v)) if k in('KR','TM') else np.clip(med/v.sv.fillna(med).values,lo,hi)),sh)
for tgt in (0.15,0.20):
    f=lambda k,v:np.clip(tgt/trv.asof(pd.to_datetime(v.signal)).fillna(tgt).values,0.4,1.0)
    ev(f'相場の値動きで調整 目標{tgt}',withm(f),sh)
