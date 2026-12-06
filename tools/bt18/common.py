exec(open('/home/claude/bt18/feat.py').read())
MK=pickle.load(open(D18+'mkt.pkl','rb'))
def addm(d,col='signal',strict=False):
    d=add(d,col)
    for c in MK.columns:
        s=MK[c].dropna(); dd=pd.to_datetime(d[col])-(pd.Timedelta(days=1) if strict else pd.Timedelta(0))
        i=np.searchsorted(s.index.values,dd.values,side='right')-1
        d[c]=np.where(i>=0,s.values[np.clip(i,0,None)],np.nan)
    d['iv_chg']=d['iv']; d['nk_oi5']=np.nan
    return d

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
