exec(open('/home/claude/bt18/common.py').read())
F=pickle.load(open(D18+'feat_all.pkl','rb'))
MAC2=MAC.copy()
def mac_feats(d,strict):
    d=d.copy()
    for nm,s in (('usd20',MAC2.usdjpy.pct_change(20)),('us10y_20',MAC2.us10y.diff(20)),('sox20',MAC2.sox.pct_change(20)),('oil20',MAC2.oil.pct_change(20)),('spx20',MAC2.spx.pct_change(20)),('spx200',MAC2.spx/MAC2.spx.rolling(200).mean()-1)):
        d[nm]=prior(s,d.signal,1) if s.notna().any() else np.nan
    return d
feats=['ret5','ret20','ret60','ret120','rsi','vratio','d52h','d52l','dev75','atr','logpx','sec20','ab200','nhnl','ad20','smr','lchg4','mbuy_new','short_sell','mclose','to_earn','to_exdiv','usd20','us10y_20','sox20','oil20','spx20','spx200','vix','t200','t60','t20','pcr','FrgnBal4','IndBal4']
out=[]
for k,d in F.items():
    d=mac_feats(addm(d,strict=(k=='GD')),k=='GD')
    for f in feats:
        if f not in d: continue
        x=d[[f,'ret','P']].replace([np.inf,-np.inf],np.nan).dropna()
        if len(x)<150: continue
        q=x[f].quantile([1/3,2/3]).values
        if q[0]==q[1]: continue
        lo=x[x[f]<=q[0]]; mid=x[(x[f]>q[0])&(x[f]<q[1])]; hi=x[x[f]>=q[1]]
        g=lambda z:z.groupby('P',observed=False).ret.mean()*100
        dl,dm,dh=g(lo),g(mid),g(hi)
        per=[p for p in ['08-13','14-19','20-26'] if p in dl.index and dl[p]==dl[p] and dh.get(p)==dh.get(p)]
        diff=[dh[p]-dl[p] for p in per]
        cons=len(per)>=2 and (all(v>0 for v in diff) or all(v<0 for v in diff))
        score=min(abs(v) for v in diff) if cons else 0
        out.append(dict(手法=k,特徴=f,件数=len(x),区切り=f'{q[0]:.3g}/{q[1]:.3g}',低=' '.join(f'{v:+.1f}' for v in dl.values),中=' '.join(f'{v:+.1f}' for v in dm.values),高=' '.join(f'{v:+.1f}' for v in dh.values),一貫=cons,最小差=round(score,1)))
R=pd.DataFrame(out); pd.set_option('display.width',260); pd.set_option('display.max_rows',500)
R=R[R.一貫].sort_values(['手法','最小差'],ascending=[True,False])
print(R.to_string(index=False)); R.to_pickle(D18+'screen3.pkl')
