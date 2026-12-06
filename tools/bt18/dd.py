exec(open('/home/claude/bt18/pool.py').read())
def ddinfo(t,C,lev,label):
    us=np.zeros(len(DAYS)); DV=DAYS.values
    for q in t[t.side!='空売り'].itertuples():
        i=np.searchsorted(DV,np.datetime64(q.entry)); j=np.searchsorted(DV,np.datetime64(q.exit)); us[i:max(j,i+1)]+=q.amt
    it=pd.Series(-np.maximum(us-C,0)*0.028/250,index=DAYS)
    d=t.groupby('exit').net.sum(); d.index=pd.to_datetime(d.index); d=d.reindex(DAYS,fill_value=0)+it
    eq=d.cumsum(); dd=eq-eq.cummax()
    # 落ち込みの大きい山を5つ
    print('==',label)
    tmp=dd.copy(); shown=0
    while shown<6:
        b=tmp.idxmin(); v=tmp.min()
        if v>-200e4: break
        pk=eq[:b].idxmax(); rec=eq[b:][eq[b:]>=eq[pk]]; end=rec.index[0] if len(rec) else DAYS[-1]
        w=t[(pd.to_datetime(t.exit)>pk)&(pd.to_datetime(t.exit)<=b)]
        print(f'{pk.date()}→{b.date()}（回復 {end.date()}）{v/1e4:,.0f}万円 内訳:',(w.groupby('side').net.sum()/1e4).round().to_dict())
        tmp[pk:end]=0; shown+=1
r,t,y=pickle.load(open(D18+'final2_personal.pkl','rb')); ddinfo(t,1.5e7,1.3,'個人')
r,t,y=pickle.load(open(D18+'final2_corp.pkl','rb')); ddinfo(t,5e7,1.0,'法人')
