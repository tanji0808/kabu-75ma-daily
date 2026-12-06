exec(open('/home/claude/bt18/dd2.py').read().split("res=[]")[0])
exec(open('/home/claude/bt18/ddt2.py').read().split("def g2")[0].split("def eps")[1].join(["def eps",""]) if False else "")
def eps(t,C=1.5e7):
    us=np.zeros(len(DAYS)); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=pd.Series(-np.maximum(us-C,0)*0.028/250,index=DAYS)
    d=t.groupby('exit').net.sum(); d.index=pd.to_datetime(d.index); d=d.reindex(DAYS,fill_value=0)+it
    eq=d.cumsum(); dd=eq-eq.cummax(); tmp=dd.copy()
    for _ in range(4):
        b=tmp.idxmin(); v=tmp.min()
        if v>-150e4: break
        pk=eq[:b].idxmax(); rec=eq[b:][eq[b:]>=eq[pk]]; end=rec.index[0] if len(rec) else DAYS[-1]
        w=t[(pd.to_datetime(t.exit)>pk)&(pd.to_datetime(t.exit)<=b)]
        print('   ',f'{pk.date()}→{b.date()} {v/1e4:,.0f}万',(w.groupby('side').net.sum()/1e4).round().astype(int).to_dict()); tmp[pk:end]=0
for caps in ({'RB':0.25,'GD':0.4},{'RB':0.25,'GD':0.4,'新高値':0.3}):
    r,t=P2(caps=caps); print(caps,{a:r[a] for a in ('計','落込')}); eps(t)
