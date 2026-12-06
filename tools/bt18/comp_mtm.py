exec(open("/home/claude/bt18/comp_cmp.py").read().split("YRS=")[0])
PX=pickle.load(open('/home/claude/jqp/prices.pkl','rb'))
DI=DAYS
def mtm(t,C):
    v=np.zeros(len(DI)); DV=DI.values; us=np.zeros(len(DI))
    for q in t.itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit))
        if q.side!='空売り': us[i:max(j,i+1)]+=q.amt
        sg=-1 if q.side=='空売り' else 1; done=0.0
        df=PX.get(q.code)
        if df is not None and j>i:
            c=df.Close.reindex(DI[i:j+1]).ffill(); o=df.Open.reindex(DI[i:i+1])
            base=o.iloc[0] if o.notna().all() else c.iloc[0]
            path=sg*q.amt*(c.values[:-1]/base-1)   # 前日までの含み
            path=np.nan_to_num(path); inc=np.diff(np.concatenate([[0],path])); v[i:j]+=inc; done=path[-1] if len(path) else 0
        v[j]+=q.net-done
    v-=np.maximum(us-C,0)*0.028/250
    return pd.Series(v,index=DI)
YRS=[str(v) for v in range(2008,2027)]; out={}
for nm,(S,sh) in CF.items():
    E=1.5e7; rows=[]; carry=0
    for y_ in YRS:
        _,t,yy=sim2(S,E,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
        t=t[pd.to_datetime(t.exit).dt.year==int(y_)]
        d=mtm(t,E); d=d[d.index.year==int(y_)]; eq=d.cumsum()
        ddy=(eq-np.maximum(eq.cummax(),0)).min(); low=min(eq.min(),0)
        g=yy.get(y_,0); base=g+carry; tx=max(base,0)*0.20315; carry=min(base,0)
        rows.append(dict(年=y_,元手=E,利益=g,税=tx,年末=E+g-tx,最大含み損=ddy,年初比最低=low)); E+=g-tx
    out[nm]=pd.DataFrame(rows); print(nm,flush=True)
    print((out[nm].set_index('年')[['元手','利益','最大含み損','年初比最低']]/1e4).round().to_string(),flush=True)
pickle.dump(out,open('comp_mtm.pkl','wb'))
