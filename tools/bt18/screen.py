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
S=load_src(); SH=pd.read_pickle(D18+'short.pkl'); S['空売り']=SH.assign(ret=SH.ret)
feats=['vix','spx1','t200','t60','t20','pcr','iv','FrgnBal4','IndBal4','InvTrBal4','BusCoBal4','TrstBnkBal4','short_ratio','alert_n','mkt_mratio','mkt_long4']
out=[]
for k,d in S.items():
    d=addm(d,strict=(k=='GD'))
    for f in feats:
        x=d[[f,'ret','P']].dropna()
        if len(x)<150: continue
        q=x[f].quantile([1/3,2/3]).values
        lo=x[x[f]<=q[0]]; hi=x[x[f]>=q[1]]
        g=lambda z:z.groupby('P',observed=False).ret.mean()
        dl,dh=g(lo),g(hi); diff=(dh-dl)
        ok=diff.dropna()
        cons=len(ok)>=2 and (all(ok>0) or all(ok<0))
        out.append(dict(m=k,f=f,n=len(x),q1=round(q[0],2),q2=round(q[1],2),low_08=round(dl.get('08-13',np.nan)*100,1),low_14=round(dl.get('14-19',np.nan)*100,1),low_20=round(dl.get('20-26',np.nan)*100,1),
                        hi_08=round(dh.get('08-13',np.nan)*100,1),hi_14=round(dh.get('14-19',np.nan)*100,1),hi_20=round(dh.get('20-26',np.nan)*100,1),cons=cons))
R=pd.DataFrame(out); pd.set_option('display.width',250)
print(R[R.cons].to_string(index=False))
