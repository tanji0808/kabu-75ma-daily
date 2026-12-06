exec(open("/home/claude/bt18/comp_mtm.py").read().split("\nYRS=")[0])
for nm,(S,sh) in CF.items():
    r,t,yy=sim2(S,1.5e7,useP,unP,lev=1.3,cap_per=3e6,short=sh,side_cap={'RB':0.30,'GD':0.40})
    d=mtm(t,1.5e7); eq=d.cumsum(); m=eq-eq.cummax(); b=m.idxmin(); a=eq[:b].idxmax()
    print(nm,'確定ベース',r['落込'],'含み込み',round(m.min()/1e4),a.date(),'→',b.date(),flush=True)
    m2=m[m.index>='2010-07-01']; print('   2010-07以降の含み込み',round((eq[eq.index>='2010-07-01']-eq[eq.index>='2010-07-01'].cummax()).min()/1e4))
