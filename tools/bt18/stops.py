exec(open('/home/claude/bt18/dd10.py').read())
S0,sh=CF['休む']
for k in ('新高値','IR','IPO'):
    v=S0[k]; h=(pd.to_datetime(v.exit)-pd.to_datetime(v.entry)).dt.days
    print(k,'件数',len(v),'保有日数 中央',h.median(),'平均ret',round(v.ret.mean(),3),'最小ret',round(v.ret.min(),2))
def restop(v,sl=None,tr=None):
    ret=v.ret.values.copy(); ex=v.exit.values.copy()
    for i,(c,e,x) in enumerate(zip(v.code,v.entry,v.exit)):
        df=PX.get(c)
        if df is None: continue
        p=df.loc[e:x]
        if len(p)<3: continue
        o0=p.Open.iloc[0]; pk=o0
        for j in range(len(p)-1):
            cl=p.Close.iloc[j]; pk=max(pk,cl)
            hit=(sl and cl<=o0*(1-sl)) or (tr and cl<=pk*(1-tr))
            if hit:
                o1=p.Open.iloc[j+1]; r=o1/o0-1
                if r<ret[i] or True: ret[i]=r; ex[i]=p.index[j+1].strftime('%Y-%m-%d')
                break
    return v.assign(ret=ret,exit=ex)
ev('休む（今）',S0,sh)
for sl,tr in ((0.08,None),(0.12,None),(None,0.12),(None,0.18),(0.10,0.15)):
    S=dict(S0)
    for k in ('新高値','IR','IPO'): S[k]=restop(S0[k],sl,tr)
    ev(f'新高値・IR・IPOに損切{sl} 高値から{tr}',S,sh)
