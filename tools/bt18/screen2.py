exec(open('/home/claude/bt18/screen.py').read().split("S=load_src()")[0])
V=pickle.load(open(D18+'val.pkl','rb')); EX=pickle.load(open('/home/claude/jqp/extra.pkl','rb'))
def stockf(d,col='signal',strict=False):
    d=d.copy(); dd=pd.to_datetime(d[col])-(pd.Timedelta(days=1) if strict else pd.Timedelta(0))
    for nm in ('PBR','PER','PREL','DY','FS'):
        M=V[nm]; out=np.full(len(d),np.nan)
        for i,(c,t) in enumerate(zip(d.code,dd)):
            if c in M.columns:
                s=M[c]; j=s.index.searchsorted(t,side='right')-1
                if j>=0: out[i]=s.iloc[j]
        d[nm.lower()]=out
    cap=np.full(len(d),np.nan); px=np.full(len(d),np.nan)
    for i,(c,t) in enumerate(zip(d.code,dd)):
        e=EX.get(c)
        if e is not None:
            j=e.index.searchsorted(t,side='right')-1
            if j>=0: cap[i]=e.MktCap.iloc[j]
        p=P.get(c) if 'P' in globals() else None
    d['mcap']=np.log10(cap+1)
    return d
S=load_src(); SH=pd.read_pickle(D18+'short.pkl'); S['空売り']=SH
feats=['pbr','per','prel','dy','fs','mcap']
out=[]
for k,d in S.items():
    if k=='KR': continue
    d=add(stockf(d,strict=(k=='GD')))
    for f in feats:
        x=d[[f,'ret','P']].dropna()
        if len(x)<150: continue
        q=x[f].quantile([1/3,2/3]).values; lo=x[x[f]<=q[0]]; hi=x[x[f]>=q[1]]
        g=lambda z:z.groupby('P',observed=False).ret.mean(); dl,dh=g(lo),g(hi); ok=(dh-dl).dropna()
        cons=len(ok)>=2 and (all(ok>0) or all(ok<0))
        out.append(dict(m=k,f=f,n=len(x),q1=round(q[0],2),q2=round(q[1],2),low=[round(v*100,1) for v in dl.values],hi=[round(v*100,1) for v in dh.values],cons=cons))
R=pd.DataFrame(out); pd.set_option('display.width',250); print(R.to_string(index=False))
