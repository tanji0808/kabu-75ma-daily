exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
S,sh=CF['休む']
r,t,yy=sim2(S,1.5e7,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
t.to_pickle('t_yasumu.pkl')
for y_ in range(2008,2027):
    ty=t[pd.to_datetime(t.exit).dt.year==y_]
    d=mtm(ty,1.5e7); d=d[d.index.year==y_]; eq=d.cumsum(); m=eq-eq.cummax(); b=m.idxmin(); a=eq[:b].idxmax() if (eq[:b]>0).any() else eq.index[0]
    # 期間中の手法別寄与
    parts={}
    for sd,g in ty.groupby('side'):
        e2=mtm(g,1e12); parts[sd]=round((e2[b]-0 if False else e2[(e2.index>a)&(e2.index<=b)].sum())/1e4)
    print(y_,round(m.min()/1e4),a.date(),'→',b.date(),parts,flush=True)
